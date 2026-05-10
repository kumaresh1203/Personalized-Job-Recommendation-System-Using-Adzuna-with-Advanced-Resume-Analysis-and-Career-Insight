import re

SKILL_RESOURCES = {
    # Data & Analytics
    "Excel": [
        "https://support.microsoft.com/en-us/office/excel-for-windows-training-9bc05390-e94c-46af-a5b3-d7c22f6990bb",
        "https://www.coursera.org/learn/excel-basics-data-analysis-ibm",
        "https://www.udemy.com/course/microsoft-excel-2013-from-beginner-to-advanced-and-beyond/",
    ],
    "Power BI": [
        "https://learn.microsoft.com/en-us/power-bi/",
        "https://www.microsoft.com/en-us/power-platform/products/power-bi/learning",
        "https://www.coursera.org/learn/power-bi-fundamentals",
    ],
    "Tableau": [
        "https://www.tableau.com/learn/training",
        "https://help.tableau.com/current/guides/get-started-tutorial/en-us/get-started-tutorial-home.htm",
        "https://www.coursera.org/specializations/data-visualization",
    ],
    "Data Visualization": [
        "https://www.tableau.com/learn/articles/data-visualization",
        "https://d3js.org/",
        "https://www.coursera.org/learn/datavisualization",
    ],
    "SQL": [
        "https://www.w3schools.com/sql/",
        "https://mode.com/sql-tutorial/",
        "https://www.coursera.org/learn/sql-for-data-science",
        "https://sqlzoo.net/",
    ],
    "Statistics": [
        "https://www.khanacademy.org/math/statistics-probability",
        "https://www.coursera.org/learn/stanford-statistics",
    ],
    # Programming Languages
    "Python": [
        "https://docs.python.org/3/tutorial/",
        "https://www.learnpython.org/",
        "https://www.coursera.org/specializations/python",
        "https://realpython.com/",
    ],
    "Java": [
        "https://docs.oracle.com/javase/tutorial/",
        "https://www.w3schools.com/java/",
        "https://www.coursera.org/specializations/java-programming-fundamentals",
    ],
    "JavaScript": [
        "https://developer.mozilla.org/en-US/docs/Learn/JavaScript",
        "https://javascript.info/",
        "https://www.freecodecamp.org/learn/javascript-algorithms-and-data-structures/",
    ],
    "Typescript": [
        "https://www.typescriptlang.org/docs/",
        "https://www.udemy.com/course/understanding-typescript/",
    ],
    "Kotlin": [
        "https://kotlinlang.org/docs/home.html",
        "https://play.kotlinlang.org/",
        "https://developer.android.com/courses/android-basics-kotlin/course",
    ],
    "Swift": [
        "https://www.swift.org/documentation/",
        "https://docs.swift.org/swift-book/documentation/the-swift-programming-language/aboutswift/",
        "https://cs193p.sites.stanford.edu/",
    ],
    "Objective-C": [
        "https://developer.apple.com/library/archive/documentation/Cocoa/Conceptual/ProgrammingWithObjectiveC/Introduction/Introduction.html",
        "https://www.tutorialspoint.com/objective_c/index.htm",
    ],
    # Machine Learning / AI
    "Machine Learning": [
        "https://www.coursera.org/specializations/machine-learning-introduction",
        "https://developers.google.com/machine-learning/crash-course",
        "https://scikit-learn.org/stable/user_guide.html",
    ],
    "Deep Learning": [
        "https://www.coursera.org/specializations/deep-learning",
        "https://www.fast.ai/",
        "https://d2l.ai/",
    ],
    "TensorFlow": [
        "https://www.tensorflow.org/learn",
        "https://www.coursera.org/professional-certificates/tensorflow-in-practice",
        "https://www.tensorflow.org/tutorials",
    ],
    "PyTorch": [
        "https://pytorch.org/tutorials/",
        "https://course.fast.ai/",
        "https://www.coursera.org/learn/deep-neural-networks-with-pytorch",
    ],
    "Scikit-Learn": [
        "https://scikit-learn.org/stable/getting_started.html",
        "https://scikit-learn.org/stable/user_guide.html",
        "https://www.datacamp.com/courses/supervised-learning-with-scikit-learn",
    ],
    "NLP": [
        "https://www.nltk.org/book/",
        "https://huggingface.co/learn/nlp-course/",
        "https://www.coursera.org/specializations/natural-language-processing",
    ],
    "Transformers": [
        "https://huggingface.co/docs/transformers/index",
        "https://huggingface.co/learn/nlp-course/chapter1/1",
        "https://arxiv.org/abs/1706.03762",
    ],
    "Computer Vision": [
        "https://www.coursera.org/specializations/deep-learning",
        "https://cs231n.stanford.edu/",
    ],
    "OpenCV": [
        "https://docs.opencv.org/4.x/d9/df8/tutorial_root.html",
        "https://www.pyimagesearch.com/",
    ],
    "LLM": [
        "https://www.deeplearning.ai/short-courses/large-language-models-semantic-search/",
        "https://huggingface.co/learn/nlp-course/chapter1/1",
        "https://www.coursera.org/learn/generative-ai-with-llms",
    ],
    "LangChain": [
        "https://python.langchain.com/docs/introduction/",
        "https://www.deeplearning.ai/short-courses/langchain-for-llm-application-development/",
        "https://www.udemy.com/course/langchain/",
    ],
    "MLOps": [
        "https://ml-ops.org/",
        "https://www.coursera.org/specializations/machine-learning-engineering-for-production-mlops",
        "https://www.deeplearning.ai/courses/machine-learning-engineering-for-production-mlops/",
    ],
    "Prompt Engineering": [
        "https://www.deeplearning.ai/short-courses/chatgpt-prompt-engineering-for-developers/",
        "https://learnprompting.org/docs/intro",
        "https://www.coursera.org/learn/prompt-engineering",
    ],
    # Python Libraries
    "NumPy": [
        "https://numpy.org/learn/",
        "https://numpy.org/doc/stable/user/quickstart.html",
        "https://www.w3schools.com/python/numpy/default.asp",
    ],
    "Pandas": [
        "https://pandas.pydata.org/docs/getting_started/index.html",
        "https://www.kaggle.com/learn/pandas",
        "https://realpython.com/pandas-dataframe/",
    ],
    # Web Development
    "HTML": [
        "https://developer.mozilla.org/en-US/docs/Learn/HTML",
        "https://www.w3schools.com/html/",
        "https://www.freecodecamp.org/learn/responsive-web-design/",
    ],
    "CSS": [
        "https://developer.mozilla.org/en-US/docs/Learn/CSS",
        "https://www.w3schools.com/css/",
        "https://www.freecodecamp.org/learn/responsive-web-design/#css-flexbox",
    ],
    "React": [
        "https://react.dev/learn",
        "https://www.freecodecamp.org/learn/front-end-development-libraries/#react",
        "https://www.coursera.org/learn/react-basics",
    ],
    "Redux": [
        "https://redux.js.org/introduction/getting-started",
        "https://egghead.io/courses/fundamentals-of-redux-course-from-dan-abramov-bd5cc867",
        "https://www.udemy.com/course/react-redux/",
    ],
    "Node.js": [
        "https://nodejs.org/en/learn/getting-started/introduction-to-nodejs",
        "https://www.udemy.com/course/the-complete-nodejs-developer-course-2/",
    ],
    "Django": [
        "https://docs.djangoproject.com/en/stable/intro/tutorial01/",
        "https://www.coursera.org/specializations/django",
    ],
    "Flask": [
        "https://flask.palletsprojects.com/en/stable/quickstart/",
        "https://www.youtube.com/watch?v=Z1RJmh_OqeA",
        "https://www.udemy.com/course/rest-api-flask-and-python/",
    ],
    "REST API": [
        "https://restfulapi.net/",
        "https://developer.mozilla.org/en-US/docs/Glossary/REST",
        "https://www.coursera.org/learn/api-development",
    ],
    "FastAPI": [
        "https://fastapi.tiangolo.com/tutorial/",
        "https://www.udemy.com/course/fastapi-the-complete-course/",
    ],
    "Spring": [
        "https://docs.spring.io/spring-framework/reference/index.html",
        "https://www.coursera.org/learn/spring-mvc-rest-controller",
        "https://www.udemy.com/course/spring-hibernate-tutorial/",
    ],
    # Mobile Development
    "XML": [
        "https://www.w3schools.com/xml/",
        "https://developer.android.com/guide/topics/ui/declaring-layout",
        "https://www.tutorialspoint.com/xml/index.htm",
    ],
    "SwiftUI": [
        "https://developer.apple.com/tutorials/swiftui",
        "https://www.hackingwithswift.com/100/swiftui",
    ],
    "Xcode": [
        "https://developer.apple.com/xcode/",
        "https://www.udemy.com/course/ios-13-app-development-bootcamp/",
    ],
    # DevOps & Cloud
    "AWS": [
        "https://aws.amazon.com/training/",
        "https://explore.skillbuilder.aws/",
        "https://www.coursera.org/specializations/aws-fundamentals",
    ],
    "Azure": [
        "https://learn.microsoft.com/en-us/training/azure/",
        "https://azure.microsoft.com/en-us/get-started/",
        "https://www.coursera.org/learn/cloud-azure-intro",
    ],
    "GCP": [
        "https://cloud.google.com/learn/training",
        "https://www.coursera.org/specializations/gcp-architecture",
        "https://cloudskillsboost.google/",
    ],
    "Docker": [
        "https://docs.docker.com/get-started/",
        "https://www.docker.com/101-tutorial/",
        "https://www.udemy.com/course/docker-mastery/",
    ],
    "Kubernetes": [
        "https://kubernetes.io/docs/tutorials/kubernetes-basics/",
        "https://www.coursera.org/learn/google-kubernetes-engine",
        "https://www.udemy.com/course/learn-kubernetes/",
    ],
    "CI/CD": [
        "https://www.atlassian.com/continuous-delivery",
        "https://docs.github.com/en/actions",
    ],
    "Jenkins": [
        "https://www.jenkins.io/doc/tutorials/",
        "https://www.udemy.com/course/jenkins-from-zero-to-hero/",
        "https://www.tutorialspoint.com/jenkins/index.htm",
    ],
    "Linux": [
        "https://linuxjourney.com/",
        "https://www.linux.org/forums/#linux-tutorials.122",
    ],
    "Terraform": [
        "https://developer.hashicorp.com/terraform/tutorials",
        "https://www.udemy.com/course/terraform-beginner-to-advanced/",
    ],
    "Cloud Architecture": [
        "https://aws.amazon.com/architecture/",
        "https://cloud.google.com/architecture",
        "https://learn.microsoft.com/en-us/azure/architecture/",
    ],
    # Data Engineering
    "Spark": [
        "https://spark.apache.org/docs/latest/",
        "https://www.coursera.org/learn/scala-spark-big-data",
        "https://www.udemy.com/course/apache-spark-with-scala-hands-on-with-big-data/",
    ],
    "Hadoop": [
        "https://hadoop.apache.org/docs/stable/",
        "https://www.coursera.org/learn/big-data-introduction",
        "https://www.udemy.com/course/the-ultimate-hands-on-hadoop-tame-your-big-data/",
    ],
    "Airflow": [
        "https://airflow.apache.org/docs/apache-airflow/stable/tutorial/index.html",
        "https://www.astronomer.io/guides/",
        "https://www.udemy.com/course/the-complete-hands-on-course-to-master-apache-airflow/",
    ],
    # Security
    "Network Security": [
        "https://www.coursera.org/learn/network-security-database-vulnerabilities",
        "https://www.cybrary.it/catalog/",
    ],
    "Ethical Hacking": [
        "https://www.eccouncil.org/train-certify/certified-ethical-hacker-ceh/",
        "https://www.udemy.com/course/learn-ethical-hacking-from-scratch/",
        "https://tryhackme.com/",
    ],
    "Cryptography": [
        "https://www.coursera.org/learn/crypto",
        "https://cryptohack.org/",
        "https://www.udemy.com/course/cryptography/",
    ],
    "Security Tools": [
        "https://www.kali.org/tools/",
        "https://owasp.org/",
    ],
    # CS Fundamentals
    "Algorithms": [
        "https://www.coursera.org/specializations/algorithms",
        "https://leetcode.com/",
        "https://algs4.cs.princeton.edu/home/",
    ],
    "Data Structures": [
        "https://www.coursera.org/specializations/data-structures-algorithms",
        "https://visualgo.net/en",
        "https://www.geeksforgeeks.org/data-structures/",
    ],
    # Version Control
    "Git": [
        "https://git-scm.com/doc",
        "https://www.atlassian.com/git/tutorials",
        "https://www.coursera.org/learn/introduction-git-github",
        "https://learngitbranching.js.org/",
    ],
    # QA & Testing
    "Automation Testing": [
        "https://www.selenium.dev/documentation/",
        "https://testautomationu.applitools.com/",
    ],
    "Manual Testing": [
        "https://www.guru99.com/manual-testing.html",
        "https://www.coursera.org/learn/introduction-software-testing",
        "https://www.udemy.com/course/qa-software-testing-training-course/",
    ],
    "Selenium": [
        "https://www.selenium.dev/documentation/webdriver/getting_started/",
        "https://www.udemy.com/course/selenium-webdriver-with-python3/",
    ],
    "PostMan": [
        "https://learning.postman.com/docs/getting-started/introduction/",
        "https://www.udemy.com/course/postman-the-complete-guide/",
    ],
    "Test Cases": [
        "https://www.guru99.com/test-case.html",
        "https://www.softwaretestinghelp.com/how-to-write-test-case/",
        "https://www.coursera.org/learn/introduction-software-testing",
    ],
    # Product & Management
    "Agile": [
        "https://www.agilealliance.org/agile101/",
        "https://www.coursera.org/learn/agile-planning-for-software-products",
        "https://www.scrum.org/resources/scrum-guide",
    ],
    "Market Research": [
        "https://www.coursera.org/learn/market-research",
        "https://www.qualtrics.com/blog/market-research/",
    ],
    "Product Strategy": [
        "https://www.coursera.org/learn/uva-darden-digital-product-management",
        "https://www.producttalk.org/",
        "https://www.udemy.com/course/become-a-product-manager-learn-the-skills-get-a-job/",
    ],
    "Stakeholder Management": [
        "https://www.coursera.org/learn/stakeholder-management",
        "https://www.mindtools.com/pages/article/newPPM_07.htm",
    ],
    # Design
    "Figma": [
        "https://help.figma.com/hc/en-us/categories/360002051613",
        "https://www.figma.com/resources/learn-design/",
        "https://www.udemy.com/course/figma-ux-ui-design-user-experience-tutorial-course/",
    ],
    "Prototyping": [
        "https://www.interaction-design.org/literature/topics/prototyping",
        "https://www.nngroup.com/articles/ux-prototype-hi-lo-fidelity/",
    ],
    "User Research": [
        "https://www.nngroup.com/articles/ux-research-cheat-sheet/",
        "https://www.coursera.org/learn/ux-research-at-scale",
        "https://www.interaction-design.org/literature/topics/user-research",
    ],
    "Wireframing": [
        "https://balsamiq.com/learn/",
        "https://www.udemy.com/course/the-complete-app-design-course-ux-and-ui-design/",
    ],
    # Blockchain
    "Solidity": [
        "https://docs.soliditylang.org/en/stable/",
        "https://cryptozombies.io/",
        "https://www.udemy.com/course/ethereum-and-solidity-the-complete-developers-guide/",
    ],
    "Ethereum": [
        "https://ethereum.org/en/developers/docs/",
        "https://cryptozombies.io/",
    ],
    "Smart Contracts": [
        "https://ethereum.org/en/smart-contracts/",
        "https://docs.openzeppelin.com/contracts/",
        "https://www.udemy.com/course/ethereum-and-solidity-the-complete-developers-guide/",
    ],
    # Soft Skills
    "Communication": [
        "https://www.coursera.org/learn/wharton-communication-skills",
        "https://www.linkedin.com/learning/topics/communication",
        "https://hbr.org/topic/communication",
    ],
    "Teamwork": [
        "https://www.coursera.org/learn/leadership-collaboration",
        "https://www.mindtools.com/pages/article/newTMM_53.htm",
    ],
    "Problem Solving": [
        "https://www.coursera.org/learn/creative-problem-solving",
        "https://www.mindtools.com/pages/article/newCT_96.htm",
    ],
    "Leadership": [
        "https://www.coursera.org/specializations/leadership-development",
        "https://www.mindtools.com/pages/article/newLDR_41.htm",
    ],
    "Time Management": [
        "https://www.coursera.org/learn/work-smarter-not-harder",
        "https://www.mindtools.com/pages/article/newHTE_00.htm",
    ],
    "Analytical Thinking": [
        "https://www.coursera.org/learn/analytics-excel",
        "https://www.mindtools.com/pages/article/newCT_02.htm",
    ],
    "Critical Thinking": [
        "https://www.coursera.org/learn/critical-thinking-skills",
        "https://www.mindtools.com/pages/article/newCT_06.htm",
    ],
    "Collaboration": [
        "https://www.coursera.org/learn/leadership-collaboration",
        "https://www.mindtools.com/pages/article/newTMM_53.htm",
    ],
    "Adaptability": [
        "https://www.coursera.org/learn/adaptability-and-resiliency",
        "https://www.mindtools.com/pages/article/adaptability.htm",
    ],
    "Creativity": [
        "https://www.coursera.org/learn/creative-thinking-techniques",
        "https://www.mindtools.com/pages/article/creative-thinking.htm",
    ],
}

_SKILL_RESOURCES_LOWER = {k.lower(): v for k, v in SKILL_RESOURCES.items()}


def get_resources(skill):
    urls = _SKILL_RESOURCES_LOWER.get(skill.lower(), [])
    result = []
    for url in urls:
        hostname = re.sub(r'^https?://(www\.)?', '', url).split('/')[0]
        title = hostname.replace('.', ' ').title()
        result.append({"title": title, "url": url})
    return result