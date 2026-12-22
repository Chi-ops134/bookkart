"""Runs BookKart on several servers behind a load balancer.

    python cluster.py                 3 servers, open http://localhost:8000
    python cluster.py --servers 5     more servers
    http://localhost:8000/lb-status   what each server is doing

The balancer sends each visit to the least busy server. It checks every server
every 2 seconds, skips one that stops answering, and starts it again.
Uses only Python and Django, for use on one computer.
"""
import argparse
import http.client
import json
import logging
import os
import socket
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOST = '127.0.0.1'
# Headers that belong to one connection and must not be passed on
HOP = {'connection', 'keep-alive', 'proxy-authenticate', 'proxy-authorization', 'te', 'trailer', 'transfer-encoding', 'upgrade'}
MAX_BODY = 20 * 1024 * 1024


class Server:
    def __init__(self, port):
        self.port, self.healthy, self.active, self.served, self.restarts = port, False, 0, 0, -1
        self.start()

    def start(self):
        self.restarts += 1
        self.started = time.time()
        self.process = subprocess.Popen(
            [sys.executable, str(HERE / 'cluster.py'), '--worker', str(self.port)],
            cwd=HERE, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, env={**os.environ, 'BEHIND_BALANCER': '1'})

    def check(self):
        try:
            conn = http.client.HTTPConnection(HOST, self.port, timeout=4)
            conn.request('GET', '/healthz', headers={'Host': 'localhost'})
            answer = conn.getresponse()
            answer.read()
            self.healthy = answer.status == 200
            conn.close()
        except (OSError, http.client.HTTPException):
            self.healthy = False
        if self.process.poll() is not None and time.time() - self.started > 2:
            print(f'Server {self.port} stopped. Starting it again.', flush=True)
            self.start()


class Pool:
    def __init__(self, ports):
        self.lock = threading.Lock()
        self.servers = [Server(p) for p in ports]
        for s in self.servers:
            threading.Thread(target=self.watch, args=(s,), daemon=True).start()

    def watch(self, server):
        while True:
            server.check()
            time.sleep(2 if server.healthy else .5)

    def pick(self, tried):
        with self.lock:
            ready = [s for s in self.servers if s.healthy and s not in tried]
            if not ready:
                return None
            best = min(ready, key=lambda s: (s.active, s.served))
            best.active += 1
            return best

    def release(self, server, ok):
        with self.lock:
            server.active -= 1
            server.served += ok


class Balancer(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    timeout = 60
    pool = None

    def reply(self, status, text, kind='text/plain'):
        body = text.encode()
        self.send_response(status)
        self.send_header('Content-Type', kind + '; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Connection', 'close')
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(body)
        self.close_connection = True

    def handle_any(self):
        if self.path == '/lb-status':
            return self.reply(200, json.dumps([
                {'server': s.port, 'process': s.process.pid, 'healthy': s.healthy, 'visits': s.served, 'busy_with': s.active, 'restarts': s.restarts}
                for s in self.pool.servers], indent=2), 'application/json')
        if self.headers.get('Transfer-Encoding'):
            return self.reply(411, 'Length required')
        try:
            length = int(self.headers.get('Content-Length') or 0)
        except ValueError:
            length = -1
        if length < 0:
            return self.reply(400, 'Bad request')
        if length > MAX_BODY:
            return self.reply(413, 'That upload is too large. The limit is 20 MB.')
        body = self.rfile.read(length) if length else None

        skip = HOP | {'x-forwarded-for', 'content-length'}
        headers = [(k, v) for k, v in self.headers.items() if k.lower() not in skip and '_' not in k]
        headers.append(('X-Forwarded-For', self.client_address[0]))
        if body is not None or self.command == 'POST':
            headers.append(('Content-Length', str(length)))

        tried = []
        while True:
            server = self.pool.pick(tried)
            if server is None:
                return self.reply(503, 'BookKart is starting up. Try again in a few seconds.')
            conn = http.client.HTTPConnection(HOST, server.port, timeout=60)
            try:
                conn.connect()
            except OSError:
                # Nothing was sent yet, so it is safe to try another server
                server.healthy = False
                tried.append(server)
                self.pool.release(server, False)
                continue
            ok = False
            try:
                conn.putrequest(self.command, self.path, skip_host=True, skip_accept_encoding=True)
                for k, v in headers:
                    conn.putheader(k, v)
                conn.endheaders(body)
                answer = conn.getresponse()
                data = answer.read()
                ok = True
            except (OSError, http.client.HTTPException):
                pass
            finally:
                conn.close()
                self.pool.release(server, ok)
            if not ok:
                # A plain page view can be repeated; an order or a sign-up must not be sent twice
                if self.command in ('GET', 'HEAD'):
                    tried.append(server)
                    continue
                return self.reply(502, 'Something went wrong. Go back and check before trying again.')
            break

        self.send_response_only(answer.status, answer.reason)
        for k, v in answer.getheaders():
            if k.lower() not in HOP | {'content-length'}:
                self.send_header(k, v)
        size = answer.getheader('Content-Length') if self.command == 'HEAD' else str(len(data))
        if size is not None and answer.status not in (204, 304):
            self.send_header('Content-Length', size)
        self.send_header('X-Served-By', str(server.port))
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(data)

    do_GET = do_HEAD = do_POST = do_OPTIONS = handle_any

    def log_message(self, *args):
        pass


class Front(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 128
    allow_reuse_address = os.name != 'nt'  # on Windows this would let two programs share the port

    def handle_error(self, request, client_address):
        if not isinstance(sys.exc_info()[1], OSError):  # visitors closing the page is normal
            super().handle_error(request, client_address)


def worker(port):
    # The balancer holds the other end of stdin. When it goes away, so does this server.
    threading.Thread(target=lambda: (sys.stdin.buffer.read(), os._exit(0)), daemon=True).start()
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bookexchange.settings')
    logging.getLogger('django.server').addFilter(lambda record: '/healthz' not in record.getMessage())
    from django.core.management import execute_from_command_line
    execute_from_command_line(['manage.py', 'runserver', f'{HOST}:{port}', '--noreload', '--skip-checks'])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=8000)
    parser.add_argument('--servers', type=int, default=3)
    parser.add_argument('--worker', type=int, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.worker:
        return worker(args.worker)
    ports = [args.port + n for n in range(1, args.servers + 1)]
    for p in ports:
        with socket.socket() as s:
            if s.connect_ex((HOST, p)) == 0:
                sys.exit(f'Port {p} is already in use.')
    front = Front((HOST, args.port), Balancer)
    Balancer.pool = Pool(ports)
    print(f'BookKart is on http://localhost:{args.port} with {args.servers} servers.', flush=True)
    try:
        front.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
