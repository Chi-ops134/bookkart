"""Fill the shop with sample listings.

    python manage.py add_sample_books            add them (safe to run twice)
    python manage.py add_sample_books --remove   delete the ones nobody has used
"""
import random

from django.core.management.base import BaseCommand
from book.models import Cart, OrderPlaced, Product, Wishlist

NOTE = 'Sample listing.'

# title | author | category | best for | original price | asking price | what it covers
BOOKS = """
Engineering Physics|Gaur and Gupta|1Y|First year, all branches|595|260|Optics, lasers, quantum mechanics and semiconductors.
Engineering Chemistry|Jain and Jain|1Y|First year, all branches|650|280|Water treatment, corrosion, polymers and fuels.
Basic Electrical Engineering|D.P. Kothari and I.J. Nagrath|1Y|First year, all branches|720|310|DC and AC circuits, transformers and machines. Also known as BEE.
Engineering Mechanics|S. Timoshenko and D.H. Young|1Y|First year, Mechanical and Civil|695|320|Statics, dynamics, friction and centroids.
Let Us C|Yashavant Kanetkar|1Y|First year, C programming|399|170|C programming from the basics to pointers, files and structures.
Programming in ANSI C|E. Balagurusamy|1Y|First year, C programming|610|270|C programming with solved examples and case studies.
Concepts of Physics Part 1|H.C. Verma|1Y|First year, JEE and basics|545|240|Mechanics, waves and optics with practice problems.
Concepts of Physics Part 2|H.C. Verma|1Y|First year, JEE and basics|545|245|Heat, electricity, magnetism and modern physics.
Environmental Studies|Erach Bharucha|1Y|First year, all branches|350|120|Ecosystems, pollution and natural resources. Also known as EVS.
Introduction to Algorithms|Cormen, Leiserson, Rivest and Stein|2Y|Second year, CSE and IT|1495|690|Sorting, graphs, dynamic programming and complexity. Also known as CLRS or DAA.
Data Structures Using C|Reema Thareja|2Y|Second year, CSE and IT|675|300|Arrays, linked lists, stacks, queues, trees and hashing. Also known as DSA.
Digital Design|M. Morris Mano|2Y|Second year, CSE and ECE|780|350|Logic gates, K-maps, flip-flops and counters.
Computer System Architecture|M. Morris Mano|2Y|Second year, CSE and IT|640|290|Instruction sets, pipelining and memory. Also known as COA.
Object Oriented Programming with C++|E. Balagurusamy|2Y|Second year, CSE and IT|699|310|Classes, inheritance and templates. Also known as OOP.
Java: The Complete Reference|Herbert Schildt|2Y|Second year, CSE and IT|1150|520|Core Java, collections, threads and streams.
Electronic Devices and Circuit Theory|Boylestad and Nashelsky|2Y|Second year, ECE and EEE|975|430|Diodes, BJTs, FETs and amplifiers.
Thermodynamics: An Engineering Approach|Cengel and Boles|2Y|Second year, Mechanical|1125|510|Laws of thermodynamics, cycles and gas mixtures.
Engineering Thermodynamics|P.K. Nag|2Y|Second year, Mechanical|895|390|Energy, entropy, steam and gas power cycles.
Strength of Materials|R.K. Bansal|2Y|Second year, Mechanical and Civil|690|315|Stress, strain, beams, torsion and columns. Also known as SOM.
Fluid Mechanics and Hydraulic Machines|R.K. Bansal|2Y|Second year, Mechanical and Civil|750|340|Fluid flow, pumps and turbines.
Surveying Volume 1|B.C. Punmia|2Y|Second year, Civil|495|210|Levelling, theodolite and contouring.
Operating System Concepts|Silberschatz, Galvin and Gagne|3Y|Third year, CSE and IT|989|450|Processes, scheduling, memory and file systems. Also known as OS.
Database System Concepts|Silberschatz, Korth and Sudarshan|3Y|Third year, CSE and IT|1050|480|SQL, normalisation, transactions and indexing. Also known as DBMS.
Computer Networks|Andrew S. Tanenbaum|3Y|Third year, CSE and IT|899|400|Network layers, routing and protocols. Also known as CN.
Data Communications and Networking|Behrouz A. Forouzan|3Y|Third year, CSE and ECE|945|420|Signals, switching, TCP/IP and security.
Theory of Computation|Michael Sipser|3Y|Third year, CSE|799|360|Automata, grammars and Turing machines. Also known as TOC.
Software Engineering|Roger S. Pressman|3Y|Third year, CSE and IT|925|380|Process models, testing and project management.
Compilers: Principles, Techniques, and Tools|Aho, Lam, Sethi and Ullman|3Y|Third year, CSE|990|440|Parsing, code generation and optimisation. Known as the Dragon Book.
Microprocessor Architecture, Programming and Applications|Ramesh Gaonkar|3Y|Third year, ECE and EEE|725|330|The 8085 microprocessor, programming and interfacing.
Control Systems Engineering|I.J. Nagrath and M. Gopal|3Y|Third year, ECE and EEE|830|370|Stability, root locus and state space.
Signals and Systems|Alan V. Oppenheim|3Y|Third year, ECE|920|410|Fourier, Laplace and z-transforms.
Theory of Machines|S.S. Rattan|3Y|Third year, Mechanical|780|350|Mechanisms, gears, cams and vibration.
Reinforced Concrete Design|S. Unnikrishna Pillai and Devdas Menon|3Y|Third year, Civil|895|410|Beams, slabs, columns and footings. Also known as RCC.
Artificial Intelligence: A Modern Approach|Stuart Russell and Peter Norvig|4Y|Final year, CSE and Data Science|1399|640|Search, logic, planning and learning. Also known as AI.
Pattern Recognition and Machine Learning|Christopher M. Bishop|4Y|Final year, CSE and Data Science|1850|890|Bayesian methods, kernels and graphical models. Also known as ML.
Deep Learning|Goodfellow, Bengio and Courville|4Y|Final year, CSE and Data Science|1650|780|Neural networks, optimisation and convolution.
Cryptography and Network Security|William Stallings|4Y|Final year, CSE and IT|875|390|Ciphers, keys, hashing and secure protocols.
Data Mining: Concepts and Techniques|Han, Kamber and Pei|4Y|Final year, CSE and IT|895|400|Classification, clustering and pattern mining.
Digital Image Processing|Gonzalez and Woods|4Y|Final year, CSE and ECE|1090|490|Filtering, segmentation and compression.
Wireless Communications|Theodore S. Rappaport|4Y|Final year, ECE|860|380|Cellular concepts, fading and modulation.
Power System Engineering|I.J. Nagrath and D.P. Kothari|4Y|Final year, EEE|940|420|Load flow, faults and stability.
Advanced Engineering Mathematics|Erwin Kreyszig|GH|All branches|1190|540|Differential equations, linear algebra and complex analysis. Also known as M1, M2, M3.
A Textbook of Engineering Mathematics|N.P. Bali and Manish Goyal|GH|First and second year|750|330|Calculus, matrices and differential equations with solved papers.
Higher Algebra|Hall and Knight|GH|JEE and basics|375|150|Progressions, binomials, inequalities and probability.
Linear Algebra and Its Applications|Gilbert Strang|GH|CSE, Data Science and Maths|825|380|Vector spaces, eigenvalues and decomposition.
Fundamentals of Mathematical Statistics|S.C. Gupta and V.K. Kapoor|GH|Second year, all branches|795|350|Probability, distributions and testing. Also useful for probability and statistics.
Engineering Drawing|N.D. Bhatt|CR|First year, all branches|495|220|Projections, sections and isometric views. Also known as ED or EG.
Machine Drawing|K.L. Narayana|CR|Second year, Mechanical|480|210|Assembly drawings, fasteners and joints.
Computer Graphics: C Version|Hearn and Baker|CR|Third year, CSE|790|350|Line drawing, transformations and clipping.
AutoCAD for Beginners|CADFolks|CR|First year, Mechanical and Civil|699|290|2D drafting and 3D modelling.
Technical Communication|Meenakshi Raman and Sangeeta Sharma|IC|First year, all branches|625|270|Reports, presentations and interviews.
High School English Grammar and Composition|Wren and Martin|IC|Everyone|450|180|Grammar rules, exercises and essay writing.
Word Power Made Easy|Norman Lewis|IC|Placements, CAT and GRE|299|110|Vocabulary building through word roots.
Introduction to Graph Theory|Douglas B. West|MS|Third year, CSE and Maths|750|340|Matchings, colouring, planarity and connectivity.
Discrete Mathematics and Its Applications|Kenneth H. Rosen|MS|Second year, CSE|995|450|Logic, sets, counting, graphs and trees. Also known as DM.
Graph Theory|Frank Harary|MS|Third year, CSE and Maths|495|230|Trees, connectivity and colourings.
Quantitative Aptitude for Competitive Examinations|R.S. Aggarwal|OT|Placements and exams|725|310|Arithmetic, data interpretation and shortcuts.
Cracking the Coding Interview|Gayle Laakmann McDowell|OT|Placements, CSE and IT|899|420|Interview questions on data structures and algorithms.
GATE Computer Science Previous Papers|Various|OT|GATE, CSE|650|250|Solved question papers by topic.
Clean Code|Robert C. Martin|OT|CSE and IT|1099|480|Naming, functions, testing and refactoring.
Drafting Compass and Scale Set|Drawing kit|OT|Engineering drawing classes|450|190|Compass, divider, set squares and scale.
Mini Drafter|Drawing kit|OT|Engineering drawing classes|550|240|Mini drafter for A2 and A1 sheets.
Five Point Someone|Chetan Bhagat|NV|Novel, campus life|250|90|Three IIT friends, bad grades and a lot of trouble. Fiction.
2 States|Chetan Bhagat|NV|Novel, romance|250|95|A Punjabi boy and a Tamil girl try to win over both families. Fiction.
The Alchemist|Paulo Coelho|NV|Novel, light reading|350|140|A shepherd boy travels to Egypt following his dream. Fiction.
Harry Potter and the Philosopher's Stone|J.K. Rowling|NV|Novel, fantasy|499|210|A boy finds out he is a wizard and goes to Hogwarts. Fiction.
The Kite Runner|Khaled Hosseini|NV|Novel, drama|399|160|Friendship and guilt in Kabul and California. Fiction.
To Kill a Mockingbird|Harper Lee|NV|Novel, classic|350|150|A lawyer in a small American town defends an innocent man. Fiction.
Nineteen Eighty-Four|George Orwell|NV|Novel, classic|299|120|Life under a government that watches everything. Also known as 1984. Fiction.
Pride and Prejudice|Jane Austen|NV|Novel, classic|250|100|Elizabeth Bennet and Mr Darcy. Fiction.
The God of Small Things|Arundhati Roy|NV|Novel, Indian writing|399|170|Twins growing up in Kerala. Booker Prize winner. Fiction.
The White Tiger|Aravind Adiga|NV|Novel, Indian writing|399|160|A driver from a village rises in Delhi. Booker Prize winner. Fiction.
The Guide|R.K. Narayan|NV|Novel, Indian writing|225|90|Raju the tourist guide becomes a holy man by accident. Fiction.
The Adventures of Sherlock Holmes|Arthur Conan Doyle|NV|Novel, mystery|299|110|Twelve cases solved by the famous detective. Fiction.
The Great Gatsby|F. Scott Fitzgerald|NV|Novel, classic|250|100|Parties and lost love in 1920s New York. Fiction.
The Immortals of Meluha|Amish Tripathi|NV|Novel, mythology|350|150|Shiva as a tribal leader in an ancient kingdom. Fiction.
The Hobbit|J.R.R. Tolkien|NV|Novel, fantasy|450|190|Bilbo Baggins goes on an adventure with dwarves. Fiction.
Animal Farm|George Orwell|NV|Novel, classic|199|80|Farm animals take over their farm. Fiction.
Labcoat White Size M|Lab wear|ML|Chemistry and Biology labs|480|210|Full-sleeve cotton labcoat, size M.
Labcoat White Size S|Lab wear|ML|Chemistry and Biology labs|480|200|Full-sleeve cotton labcoat, size S.
Safety Goggles|Lab wear|ML|Chemistry lab and workshop|250|90|Clear goggles for lab and workshop use.
"""


class Command(BaseCommand):
    help = 'Add (or remove) sample books'

    def add_arguments(self, parser):
        parser.add_argument('--remove', action='store_true')

    def handle(self, *args, **options):
        if options['remove']:
            used = set()
            for model in (Cart, OrderPlaced, Wishlist):
                used |= set(model.objects.values_list('product_id', flat=True))
            gone = Product.objects.filter(description__endswith=NOTE).exclude(id__in=used)
            count = gone.count()
            gone.delete()
            self.stdout.write(f'Removed {count} sample listings.')
            return
        added = 0
        # Mix the subjects, and add lab wear and kits first so that books show up as the newest
        lines = BOOKS.strip().splitlines()
        random.Random(4).shuffle(lines)
        lines.sort(key=lambda line: 'Lab wear' not in line and 'Drawing kit' not in line)
        for line in lines:
            title, author, category, best_for, old, new, about = line.split('|')
            _, created = Product.objects.get_or_create(title=title, defaults={
                'composition': author, 'category': category, 'prodapp': best_for,
                'selling_price': float(old), 'discounted_price': float(new),
                'description': f'{about} {NOTE}', 'product_image': '',
            })
            added += created
        self.stdout.write(f'Added {added} sample listings. {Product.objects.count()} items in the shop.')
