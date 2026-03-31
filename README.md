# **BrewBean Cafe System**

#### A Mock-Up System Designed for Managing Cafe Menus \& Orders:

\[!\[Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge\&logo=python\&logoColor=white)](https://python.org)

\[!\[FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge\&logo=fastapi\&logoColor=white)](https://fastapi.tiangolo.com)

\[!\[MySQL](https://img.shields.io/badge/MySQL-4479A1?style=for-the-badge\&logo=mysql\&logoColor=white)](https://mysql.com)

\[!\[Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge\&logo=docker\&logoColor=white)](https://docker.com)



\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_

##### **# SUMMARY:**



This is a downloadable web application intended for a fictional Cafe. Created by a small group as a Higher Certificate project, this project exceeded all expectations.

This web application was designed to aid waiters by automating menu changes, order placement, and reporting. The case study stated that the Cafe experienced difficulties when expanding due to physical records. Fortunately, the application solves these issues by providing a clean, user-friendly interface which allows employees to quickly and efficiently place orders, edit menu, and place orders while maintaining order and clarity. Security is also addressed via secure code structure and a login feature preventing unauthorized tampering or access respectively.



***Features include:***

1\. ***Login*** - (users cannot access the rest of the website unless they log into the system).

     i. Invalid usernames are rejected.

     ii. With each invalid password under a valid username, the application and database keeps track of the failed attempts. Three failed

         attempts warrants the account being locked for 5 minutes.

2\. ***Homepage*** - (default page with links for other parts of the website)

3\. ***Menu Changes*** - (menu page includes functionality for editing, adding, or removing items)

     i. Menu items can have their names, price, and description changed. IDs are not editable and are automatically assigned in the DB.

     ii. For new items to be added, names, descriptions, and prices are required to be entered.

     iii. Attempting to delete items results in a pop-up asking the user to confirm their decision.

4\. ***Order Changes*** - (enables staff to select menu items via checkboxes and confirm orders)

     i. Prices are totalled automatically by the system

     ii. An order requires a table number, which can be entered in a special box.

5\. ***Reporting*** - (this is the main hub of the "reporting" area. Displays links for the Staff page, Latest Report, and saved reports)

     i. Saved reports have .pdf format, are displayed on the main Report page, and can be opened in new tabs.

     ii. View Latest Report displays information about current menu and orders which have been placed in the past 7 days.

     iii. The Staff Page displays all staff members and their ids, names, and usernames.

6\. Minor features:

     i. Input checks (specifically length and amount) have been implemented in all relevant areas.

     ii. Every page has quick links for all the major sections of the website.



*Screenshots of Web Application Interface*:

!\[Login Feature](screenshots/login\_page.png)

!\[Home Page](screenshots/home\_page.png)

!\[Menu Feature](screenshots/menu\_page.png)

!\[Order Page](screenshots/order\_page.png)

!\[Main Report Area](screenshots/reprot\_page.png)





\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_

##### **# Architecture:**



The web application itself can be divided into three segments:

1\. **Front-end** (Standard HTML, CSS, and some JS)

2\. **Back-end** (Python scripts via FastAPI and SQLAlchemy)

3\. **DB** (MySQL)





###### **## *1. Front-end:***

|     **HTML Pages**     | **CSS Files** |     **JPG Files**    |

|--------------------|-----------|------------------|

|add\_item.html       | login.css |Backgroundmain.jpg|

|edit\_item.html      | menu.css  |Cakes.jpg         |

|home.html           | order.css |Coffee.jpg        |

|login.html          | style.css |		    |

|menu.html           |           |		    |

|order.html          |           |		    |

|report.html         |           |		    |

|report\_generate.html|           |		    |

|view\_staff.html     |           |		    |



No separate JS files exist.





###### **## *2. Back-end***

The back-end reaches 546 lines, with it being divided into recognizable segments. There are many comments in the file explaining how the program operates. The majority of the file is composed of defining GET and POST requests. Other areas include importing, defining DB connections, defining DB table relationships, and much more.





###### **## *3. DB***

|     **Staff**    |    **Menu**    |    **Orders**   |  **OrderItems**  |

|--------------|------------|-------------|--------------|

|StaffID       | ProductID  |OrderID      |ItemID        |

|FullName      | Name       |Time         |Quantity      |

|Role          | Description|TableNumber  |Orders\_OrderID|

|Username      | Price      |TotalPrice	  |Menu\_ProductID|

|Password      |            |Staff\_StaffID|		 |

|FailedAttempts|            |		  |		 |

|LockedUntil   |            |		  |		 |



Orders has a foreign ID key from Staff, and OrderItems have foreign ID keys from both Orders and Menu.

The original DB schema is included in this repository under "schema". In the container, the DB has no data aside for the two users in the username table.

!\[DB Schema](screenshots/schema.png)



\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_

##### **# BOOTING THE SYSTEM:**



This web application requires Docker to be installed and operational. Process for running the system:

1\. Open terminal and navigate to the location of the project folder.

2\. From there, run this command: *docker compose up --build*

3\. After execution, open your default browser and enter this specific link: *http://127.0.0.1:8172* - (Cookies must be enabled)

4\. You can close the container via this command: *docker compose stop*



Note: any data entered into the created databases will not be preserved if "docker compose down" is used instead.



With logging into the site, there are two available usernames:



| **Username** |     **Password**     |

|----------|------------------|

| Johnwait | Here'sJ0hnny!    |

| Kamawait | Alicewonder@2447 |



Open the hashgen.py file if password errors occur or to add more encrypted passwords.



\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_

##### **# Security:**



After testing, the system has been proven to be reasonably secure. Input validation prevents basic SQL attacks from being successful and the source code does not contain sensitive information. It is possible to partially see employee data on the View Staff page, but passwords are not shown. The login feature reliable prevents any unauthenticated access.

See ISSUES for discovered vulnerabilities and other issues.



\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_

##### **# ISSUES:**





1. **POST Request**

In all GET sections, an IF statement is used to redirect users without a token to prevent unauthenticated access. But this check was neglected for POST requests, allowing the use of this three-line script to inject data without logging in:



*s = requests.Session()*

*pyPay = {"name ":"breach","description":"break",”price”:10}*

*out = s.post("http://127.0.0.1:8000/menu",data=pyPay)*



The program did not check for misalignments; invalid data was accepted due to the HTML checks being bypassed. While account security was not affected by this issue, for an actual café this would result in major operation disruptions.



The vulnerability was fixed by implementing the IF check at the start of each POST section, ensuring that users must get the token by logging in before they can send data. However, the program needs updating to take erroneous data into account outside of HTML checks.



\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_

##### **# NOTES:**



The system should not be used in its current state for an actual establishment. Despite tests showing a secure and operational system, a few issues and oversights exist:

1\. Due to it relying on many external packages, the program can be vulnerable to a ***Supply Chain attack***. Any successful attack can result

   in theft of employees' personal details and general disruption to operations.

2\. The website does not currently support HTTPS, making it vulnerable to ***MITM attacks*** and ***XSS***.

3\. There is an noticeable ***absence of privilege levels***; there is currently no difference between a cook, a waiter, or a manager in the

   system.

4\. There is currently ***no manner of tracking financial transactions***, which is a requirement for most expanding establishments

5\. This program ***lacks order placement checks***. Staff can easily place orders, which may lead to errors and potentially fraudulent

   activity.



In the Edit Menu page, attempting to delete menu items which have been ordered will cause an error. This is caused by Data Integrity, as being able to delete ordered items may interfere with record reliability as well as database structure. Although recognised initially as a bug, this feature ensures best data practices.



\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_

##### **# FUTURE DEVELOPMENT:**



Further development has temporarily been put on hold, but not entirely discarded. Future plans for system improvement and explanation will include but not be limited to:

1\. Eliminate Supply Chain issues

2\. Upgrade website's protocol to HTTPS.

3\. Modify program so that at least Staff and Manager roles can be differentiated and support various privileges.

4\. Add a subsystem which tracks transactions reliably and securely.

5\. Implement an authentication method for orders to prevent mistakes and/or abuse.



\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_

##### **# CREDITS:**



Thanks especially to these people for assisting with the system's design and creation:

1\. **Charmaigne Haywood** (documentation \& webpages)

2\. **Tshegofatso Ramokgadi** (UML diagram creation \& testing)

3\. **Wandile Shai** (webpage design prototyping \& general support)



Check out my LinkedIn profile to find out more about me!

***https://www.linkedin.com/in/conor-v-487779395***



\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_

##### **## LICENSE:**

This project is licensed under the MIT License - see the \[LICENSE](LICENSE) file for details.

