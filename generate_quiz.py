import json
import os

domains = [
    "Software Development", "Data Analytics", "Data Science", "AI / Machine Learning",
    "Generative AI / NLP", "Data Engineering / Big Data", "Cloud Computing", "DevOps / SRE",
    "Cybersecurity", "Testing / QA", "Networking / Infrastructure", "Consulting / Product / Business Technology",
    "Full-Stack Development", "Backend Development", "Frontend Development"
]

# Generate at least 10 questions per domain
questions = []
id_counter = 1

def add_q(domain, q, opts, correct, expl, diff="medium"):
    global id_counter
    questions.append({
        "id": f"quiz_{id_counter:03d}",
        "domain": domain,
        "question": q,
        "options": opts,
        "correct_answer": correct,
        "explanation": expl,
        "difficulty": diff
    })
    id_counter += 1

# 1. Software Development / Backend / Full-Stack
for d in ["Software Development", "Backend Development", "Full-Stack Development"]:
    add_q(d, "Which data structure provides average O(1) lookup?", ["Array", "HashMap", "Linked List", "Stack"], "HashMap", "HashMaps use a hash function to compute an index into an array of buckets, providing O(1) average lookup.", "easy")
    add_q(d, "Which design pattern restricts instantiation of a class to a single object?", ["Factory", "Observer", "Singleton", "Decorator"], "Singleton", "The Singleton pattern ensures that a class has only one instance and provides a global point of access to it.", "easy")
    add_q(d, "In REST architecture, which HTTP method should be used to partially update a resource?", ["PUT", "PATCH", "POST", "UPDATE"], "PATCH", "PATCH is used for partial modifications to a resource, while PUT replaces the entire resource.", "medium")
    add_q(d, "What is the worst-case time complexity of Quicksort?", ["O(N log N)", "O(N)", "O(N^2)", "O(log N)"], "O(N^2)", "The worst-case scenario occurs when the pivot is the smallest or largest element, leading to O(N^2) complexity.", "medium")
    add_q(d, "Which ACID property guarantees that a transaction is all-or-nothing?", ["Atomicity", "Consistency", "Isolation", "Durability"], "Atomicity", "Atomicity ensures that all operations within a work unit are completed successfully; otherwise, the transaction is aborted.", "easy")
    add_q(d, "What is the primary purpose of a reverse proxy?", ["Hide the client's IP from the internet", "Distribute client requests to multiple backend servers", "Encrypt database passwords", "Compile code automatically"], "Distribute client requests to multiple backend servers", "A reverse proxy sits in front of web servers and forwards client requests to those servers.", "medium")
    add_q(d, "Which HTTP status code indicates 'Unauthorized'?", ["400", "401", "403", "404"], "401", "401 Unauthorized indicates that the request requires user authentication.", "easy")
    add_q(d, "What does 'SOLID' stand for in object-oriented design?", ["Simple, Object, Logic, Interface, Data", "Single Responsibility, Open-Closed, Liskov Substitution, Interface Segregation, Dependency Inversion", "Static, Overload, Local, Instance, Dynamic", "System, Output, Loop, Input, Database"], "Single Responsibility, Open-Closed, Liskov Substitution, Interface Segregation, Dependency Inversion", "SOLID principles make software designs more understandable, flexible, and maintainable.", "medium")
    add_q(d, "Which of the following is NOT a valid SQL join?", ["INNER JOIN", "OUTER JOIN", "CROSS JOIN", "REVERSE JOIN"], "REVERSE JOIN", "REVERSE JOIN is not a valid standard SQL join type.", "easy")
    add_q(d, "What is the main benefit of using a message queue like RabbitMQ or Kafka?", ["Asynchronous processing and decoupling of services", "Faster direct database queries", "Automatic HTML rendering", "Replacing REST APIs completely"], "Asynchronous processing and decoupling of services", "Message queues allow services to communicate asynchronously, improving scalability.", "medium")

# 2. Frontend Development
for d in ["Frontend Development"]:
    add_q(d, "Which CSS property is used to control the space between flex items?", ["margin", "padding", "gap", "spacing"], "gap", "The 'gap' property controls the spacing between items in Flexbox and Grid layouts.", "easy")
    add_q(d, "In React, what hook is used to manage side effects?", ["useState", "useEffect", "useMemo", "useReducer"], "useEffect", "useEffect is used to perform side effects in functional components.", "easy")
    add_q(d, "What does CORS stand for?", ["Cross-Origin Resource Sharing", "Centralized Object Rendering System", "Cascading Outer Reference Sheets", "Control Of Remote Servers"], "Cross-Origin Resource Sharing", "CORS is an HTTP-header based mechanism that allows a server to indicate any origins.", "medium")
    add_q(d, "Which HTML tag is used for the most important heading on a page?", ["<header>", "<h1>", "<title>", "<main>"], "<h1>", "<h1> represents the main heading of a page and is important for SEO and accessibility.", "easy")
    add_q(d, "What is event bubbling in the DOM?", ["Events starting from the window and going down to the target element", "Events triggering on the target element and propagating up to the window", "Events triggering multiple times on the same element", "Events that cause the browser to crash"], "Events triggering on the target element and propagating up to the window", "Event bubbling means the event propagates outward from the target element to its ancestors.", "medium")
    add_q(d, "Which method converts a JSON string into a JavaScript object?", ["JSON.stringify()", "JSON.parse()", "JSON.objectify()", "JSON.toObject()"], "JSON.parse()", "JSON.parse() parses a JSON string and constructs the JavaScript value or object described by the string.", "easy")
    add_q(d, "What is the primary purpose of a Service Worker?", ["To style web pages", "To run background tasks and enable offline capabilities", "To manage SQL databases", "To authenticate users"], "To run background tasks and enable offline capabilities", "Service workers act as proxy servers that sit between web apps, the browser, and the network.", "medium")
    add_q(d, "In CSS, what does 'rem' stand for?", ["Relative Element Margin", "Root EM", "Rendered Exact Measurement", "Responsive Element Modulator"], "Root EM", "rem units are relative to the font-size of the root element (<html>).", "medium")
    add_q(d, "Which array method returns a new array with all elements that pass a test?", ["map()", "reduce()", "filter()", "forEach()"], "filter()", "The filter() method creates a shallow copy of a portion of a given array, filtered down to just the elements from the given array that pass the test.", "easy")
    add_q(d, "What is Virtual DOM?", ["A direct copy of the real DOM used for CSS styling", "A lightweight JavaScript representation of the DOM", "A browser extension for debugging", "A cloud-based DOM rendering service"], "A lightweight JavaScript representation of the DOM", "The Virtual DOM is a programming concept where an ideal, or 'virtual', representation of a UI is kept in memory.", "medium")

# 3. Data Science / Data Analytics / AI / Machine Learning
for d in ["Data Science", "Data Analytics", "AI / Machine Learning", "Generative AI / NLP"]:
    add_q(d, "What is the main difference between supervised and unsupervised learning?", ["Supervised learning uses labeled data; unsupervised uses unlabeled data.", "Supervised learning requires more memory.", "Unsupervised learning is only for text.", "There is no difference."], "Supervised learning uses labeled data; unsupervised uses unlabeled data.", "Supervised learning maps inputs to known outputs, while unsupervised finds patterns in unlabeled data.", "easy")
    add_q(d, "Which metric is best for evaluating an imbalanced classification dataset?", ["Accuracy", "F1-Score", "Mean Squared Error", "R-Squared"], "F1-Score", "F1-Score balances Precision and Recall, making it better for imbalanced datasets than simple Accuracy.", "medium")
    add_q(d, "What is 'Overfitting' in a machine learning model?", ["When the model fails to learn the training data", "When the model learns the training data too well, including noise, and performs poorly on new data", "When the dataset is too small", "When the training process finishes too quickly"], "When the model learns the training data too well, including noise, and performs poorly on new data", "Overfitting means the model memorizes the training data but fails to generalize.", "easy")
    add_q(d, "In pandas, which method is used to view the first 5 rows of a DataFrame?", ["head()", "top()", "first()", "show()"], "head()", "df.head() returns the first n rows for the object based on position.", "easy")
    add_q(d, "What does 'TF-IDF' stand for in natural language processing?", ["Term Frequency-Inverse Document Frequency", "Text Formatting-Internal Data Filter", "Total Features-Independent Data Format", "Text Frequency-Inverse Data Frequency"], "Term Frequency-Inverse Document Frequency", "TF-IDF evaluates how important a word is to a document in a collection or corpus.", "medium")
    add_q(d, "Which activation function is most commonly used in the hidden layers of a deep neural network?", ["Sigmoid", "ReLU", "Softmax", "Step Function"], "ReLU", "Rectified Linear Unit (ReLU) is widely used because it mitigates the vanishing gradient problem.", "medium")
    add_q(d, "What is the purpose of a Validation Set?", ["To train the model parameters", "To tune hyperparameters and prevent overfitting during training", "To test the final performance of the model after all training is complete", "To increase the size of the dataset"], "To tune hyperparameters and prevent overfitting during training", "The validation set provides an unbiased evaluation of a model fit on the training dataset while tuning model hyperparameters.", "medium")
    add_q(d, "Which SQL function is used to return the number of rows in a query?", ["SUM()", "COUNT()", "TOTAL()", "MAX()"], "COUNT()", "COUNT() returns the number of rows that match a specified criterion.", "easy")
    add_q(d, "In statistics, what is the p-value?", ["The probability of the null hypothesis being true", "The probability of obtaining test results at least as extreme as the results actually observed, under the assumption that the null hypothesis is correct", "The probability of making a Type I error", "The accuracy of the model"], "The probability of obtaining test results at least as extreme as the results actually observed, under the assumption that the null hypothesis is correct", "The p-value helps determine the significance of the results.", "hard")
    add_q(d, "What is a 'Transformer' in the context of Generative AI?", ["A model architecture relying entirely on self-attention mechanisms", "A tool for converting images to text", "A hardware component for training models faster", "A classic supervised learning algorithm"], "A model architecture relying entirely on self-attention mechanisms", "The Transformer architecture, introduced in 'Attention is All You Need', uses self-attention to process sequential data.", "medium")

# 4. Cloud / DevOps / SRE
for d in ["Cloud Computing", "DevOps / SRE"]:
    add_q(d, "What does CI/CD stand for?", ["Continuous Integration / Continuous Deployment", "Code Inspection / Code Delivery", "Cloud Infrastructure / Cloud Deployment", "Continuous Iteration / Continuous Debugging"], "Continuous Integration / Continuous Deployment", "CI/CD automates the building, testing, and deployment of applications.", "easy")
    add_q(d, "In Docker, what is an 'Image'?", ["A running instance of a container", "A lightweight, standalone, executable package of software", "A virtual machine", "A cloud storage bucket"], "A lightweight, standalone, executable package of software", "An image includes everything needed to run an application: code, runtime, system tools, system libraries, and settings.", "easy")
    add_q(d, "Which AWS service is used for scalable object storage?", ["EC2", "RDS", "S3", "Lambda"], "S3", "Amazon Simple Storage Service (S3) is an object storage service.", "easy")
    add_q(d, "What is Terraform primarily used for?", ["Configuration Management", "Infrastructure as Code (IaC)", "Container Orchestration", "Continuous Integration"], "Infrastructure as Code (IaC)", "Terraform is an IaC tool that allows you to build, change, and version infrastructure safely and efficiently.", "medium")
    add_q(d, "What is a major difference between a Container and a Virtual Machine?", ["Containers require a hypervisor, VMs do not", "Containers share the host OS kernel, VMs have their own guest OS", "VMs are faster to start than containers", "Containers can only run Linux"], "Containers share the host OS kernel, VMs have their own guest OS", "Containers are lighter and faster because they share the OS kernel instead of virtualizing the hardware.", "medium")
    add_q(d, "Which tool is the industry standard for container orchestration?", ["Ansible", "Kubernetes", "Jenkins", "Prometheus"], "Kubernetes", "Kubernetes automates the deployment, scaling, and management of containerized applications.", "easy")
    add_q(d, "What does an HTTP 502 error mean?", ["Bad Gateway", "Internal Server Error", "Service Unavailable", "Gateway Timeout"], "Bad Gateway", "502 Bad Gateway means the server acting as a gateway received an invalid response from the upstream server.", "medium")
    add_q(d, "What is a 'Blue-Green Deployment'?", ["A strategy where you route all traffic to the cloud instead of on-prem", "A technique that reduces downtime and risk by running two identical production environments", "A method for deploying frontend and backend separately", "A database migration strategy"], "A technique that reduces downtime and risk by running two identical production environments", "Only one environment is live at a time, allowing for instant rollbacks.", "medium")
    add_q(d, "What is the primary function of Prometheus?", ["Building Docker images", "Monitoring and alerting", "Load balancing", "Managing DNS"], "Monitoring and alerting", "Prometheus is an open-source systems monitoring and alerting toolkit.", "medium")
    add_q(d, "In networking, what is a VPC?", ["Virtual Private Computer", "Virtual Private Cloud", "Verified Public Connection", "Variable Protocol Configuration"], "Virtual Private Cloud", "A VPC enables you to launch resources into a virtual network that you've defined.", "easy")

# 5. Cybersecurity / Networking
for d in ["Cybersecurity", "Networking / Infrastructure"]:
    add_q(d, "What does a Firewall do?", ["Speeds up internet connections", "Monitors and controls incoming and outgoing network traffic based on predetermined security rules", "Encrypts all hard drive data", "Generates strong passwords automatically"], "Monitors and controls incoming and outgoing network traffic based on predetermined security rules", "Firewalls establish a barrier between a trusted network and an untrusted network.", "easy")
    add_q(d, "What is a DDoS attack?", ["Distributed Denial of Service", "Direct Data Overwrite System", "Data Decryption of Server", "Digital Domain Online Security"], "Distributed Denial of Service", "A DDoS attack attempts to disrupt normal traffic by overwhelming the target or its surrounding infrastructure with a flood of Internet traffic.", "easy")
    add_q(d, "Which protocol is used for secure communication over a computer network?", ["HTTP", "HTTPS", "FTP", "Telnet"], "HTTPS", "HTTPS encrypts the HTTP protocol using TLS/SSL.", "easy")
    add_q(d, "What is SQL Injection?", ["Injecting a database into a container", "A vulnerability where an application interferes with the queries that an application makes to its database", "A method to optimize SQL queries", "A tool for migrating databases"], "A vulnerability where an application interferes with the queries that an application makes to its database", "SQL Injection allows an attacker to view data they are not normally able to retrieve.", "medium")
    add_q(d, "What is the principle of 'Least Privilege'?", ["Giving users exactly the permissions they need to perform their jobs, and no more", "Giving administrators full access to everything", "Using the weakest encryption possible to save processing power", "Storing passwords in plain text"], "Giving users exactly the permissions they need to perform their jobs, and no more", "Least privilege minimizes the potential damage of a security breach.", "easy")
    add_q(d, "What does VPN stand for?", ["Virtual Private Network", "Visual Processing Node", "Verified Public Name", "Virtual Protocol Notation"], "Virtual Private Network", "A VPN extends a private network across a public network.", "easy")
    add_q(d, "Which layer of the OSI model does a Router operate on?", ["Layer 1 (Physical)", "Layer 2 (Data Link)", "Layer 3 (Network)", "Layer 4 (Transport)"], "Layer 3 (Network)", "Routers operate at the Network layer, routing packets based on IP addresses.", "medium")
    add_q(d, "What is Phishing?", ["A method to catch network packets", "A fraudulent attempt to obtain sensitive information by disguising as a trustworthy entity", "A way to optimize search engines", "A type of firewall configuration"], "A fraudulent attempt to obtain sensitive information by disguising as a trustworthy entity", "Phishing is a form of social engineering.", "easy")
    add_q(d, "What is asymmetric encryption?", ["Encryption using the same key for both encryption and decryption", "Encryption using a public key for encryption and a private key for decryption", "Encryption that cannot be reversed", "Encryption that is not secure"], "Encryption using a public key for encryption and a private key for decryption", "Asymmetric encryption uses key pairs (public/private).", "medium")
    add_q(d, "What does DNS stand for?", ["Domain Name System", "Data Network Service", "Digital Name Server", "Distributed Node System"], "Domain Name System", "DNS translates human-readable domain names into IP addresses.", "easy")

# 6. Consulting / Product / Testing
for d in ["Consulting / Product / Business Technology", "Testing / QA"]:
    add_q(d, "What is the primary goal of Agile methodology?", ["To write comprehensive documentation before coding", "To deliver working software incrementally and adapt to changing requirements", "To ensure no bugs exist in the software", "To maximize the number of developers on a project"], "To deliver working software incrementally and adapt to changing requirements", "Agile focuses on iterative development, team collaboration, and flexibility.", "easy")
    add_q(d, "What does MVP stand for in product development?", ["Most Valuable Player", "Minimum Viable Product", "Maximum Value Proposition", "Managed Virtual Process"], "Minimum Viable Product", "An MVP has just enough features to satisfy early customers and provide feedback for future development.", "easy")
    add_q(d, "In software testing, what is Regression Testing?", ["Testing the software to ensure that recent changes have not broken existing functionality", "Testing the software's performance under heavy load", "Testing the UI design", "Writing the initial unit tests"], "Testing the software to ensure that recent changes have not broken existing functionality", "Regression testing catches unintended side effects of code changes.", "medium")
    add_q(d, "What is an API?", ["Application Programming Interface", "Advanced Product Integration", "Automated Process Indicator", "Application Process Instance"], "Application Programming Interface", "An API allows two applications to talk to each other.", "easy")
    add_q(d, "Which of the following is a common framework for prioritizing product features?", ["RICE (Reach, Impact, Confidence, Effort)", "SOLID", "ACID", "MVC"], "RICE (Reach, Impact, Confidence, Effort)", "RICE is a widely used prioritization framework in product management.", "medium")
    add_q(d, "What is User Acceptance Testing (UAT)?", ["Testing by developers to accept their own code", "The last phase of testing where actual software users test the software to ensure it handles real-world scenarios", "Testing the server acceptance rate", "Automated testing of the UI"], "The last phase of testing where actual software users test the software to ensure it handles real-world scenarios", "UAT determines whether the system satisfies the user needs.", "medium")
    add_q(d, "What is a KPI?", ["Key Performance Indicator", "Known Product Issue", "Key Process Integration", "Kernel Panic Instance"], "Key Performance Indicator", "KPIs evaluate the success of an organization or of a particular activity.", "easy")
    add_q(d, "In a Scrum team, what is the role of the Product Owner?", ["To write the code", "To maximize the value of the product and manage the Product Backlog", "To facilitate Scrum events", "To test the software"], "To maximize the value of the product and manage the Product Backlog", "The Product Owner represents the business and users.", "medium")
    add_q(d, "What is White Box Testing?", ["Testing without knowing the internal structure of the code", "Testing that requires knowledge of the internal code and structure", "Testing only the UI", "Testing the performance only"], "Testing that requires knowledge of the internal code and structure", "White box testing examines the internal structures or workings of an application.", "medium")
    add_q(d, "What is a Stakeholder?", ["Only the investors of a company", "Anyone who has an interest in or can be affected by a project", "The lead developer", "The competitor"], "Anyone who has an interest in or can be affected by a project", "Stakeholders include users, sponsors, developers, and management.", "easy")

# Generate the problems.py file content
content = 'QUIZ_PROBLEMS = [\n'
for q in questions:
    content += f"    {json.dumps(q)},\n"
content += ']\n'

os.makedirs('backend/app/quiz_problems', exist_ok=True)
with open('backend/app/quiz_problems/__init__.py', 'w') as f:
    f.write('')
with open('backend/app/quiz_problems/problems.py', 'w', encoding='utf-8') as f:
    f.write(content)

print(f"Generated {len(questions)} quiz questions in backend/app/quiz_problems/problems.py")
