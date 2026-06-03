# MOC-SCAN Admin Panel — How Everything Works

## Table of Contents
1. [What Is This System?](#1-what-is-this-system)
2. [Software Requirements](#2-software-requirements)
3. [Who Uses This System?](#3-who-uses-this-system)
4. [The Big Picture](#4-the-big-picture)
5. [All Routes — What Each One Does](#5-all-routes--what-each-one-does)
6. [Security — How the System Knows Who You Are](#6-security--how-the-system-knows-who-you-are)
7. [Workflow 1 — Logging In](#7-workflow-1--logging-in)
8. [Workflow 2 — Managing Admins](#8-workflow-2--managing-admins)
9. [Workflow 3 — Managing Operators](#9-workflow-3--managing-operators)
10. [Workflow 4 — Managing Scanning Tasks](#10-workflow-4--managing-scanning-tasks)
11. [Workflow 5 — Dashboard](#11-workflow-5--dashboard)
12. [Workflow 6 — Booklets](#12-workflow-6--booklets)
13. [Workflow 7 — Reports & Analysis](#13-workflow-7--reports--analysis)
14. [What Each Role Can and Cannot Do](#14-what-each-role-can-and-cannot-do)
15. [How Data Is Connected](#15-how-data-is-connected)
16. [Common Scenarios — Step by Step](#16-common-scenarios--step-by-step)

---

## 1. What Is This System?

MOC-SCAN is a document scanning management system. The idea is simple:

- A company has **physical documents** (like booklets or papers) that need to be scanned digitally.
- **Operators** are the people who do the actual scanning work.
- **Admins** are the managers who assign scanning jobs to operators and keep track of progress.
- A **Super Admin** is the top-level person who manages everything, including the admins themselves.

This backend is the engine that runs behind the scenes — it stores all the data, checks who is allowed to do what, and makes sure everything is organized.

---

## 2. Software Requirements

To run this system, you need the following software installed on your computer:

### Required Software

#### Python
- **What it is:** The programming language the system is built with.
- **Version needed:** Python 3.8 or higher (recommended: Python 3.10 or 3.11).
- **Where to get it:** Download from [python.org](https://www.python.org/downloads/)
- **How to check if you have it:** Open a command window and type `python --version`

#### MongoDB
- **What it is:** The database where all the information is stored (admins, operators, tasks, documents).
- **Version needed:** MongoDB 4.4 or higher.
- **Options:**
  - **Cloud option (easier):** Use MongoDB Atlas (free tier available) at [mongodb.com/cloud/atlas](https://www.mongodb.com/cloud/atlas)
  - **Local option:** Install MongoDB Community Edition on your computer from [mongodb.com/try/download/community](https://www.mongodb.com/try/download/community)
- **What you need from it:** A connection string (looks like `mongodb+srv://username:password@cluster.mongodb.net/`)

#### pip (Python Package Installer)
- **What it is:** A tool that installs all the additional software pieces (libraries) the system needs.
- **Usually comes with:** Python installation (automatically included).
- **How to check if you have it:** Type `pip --version` in a command window.

### Required Python Libraries

These are automatically installed when you run the installation command. You don't need to download them separately:

| Library | What it does |
|---|---|
| FastAPI | The main framework that handles web requests and responses |
| Uvicorn | The server that runs the application |
| Motor | Connects Python to MongoDB and handles database operations |
| PyJWT | Creates and verifies the security passes (tokens) |
| bcrypt | Scrambles passwords so they're stored securely |
| Pydantic | Checks that incoming data is in the correct format |
| python-dotenv | Reads configuration settings from the .env file |

### System Requirements

#### Computer Specifications
- **Operating System:** Windows, macOS, or Linux
- **RAM (Memory):** At least 2 GB (4 GB or more recommended)
- **Storage:** At least 500 MB of free space
- **Internet Connection:** Required for cloud database access and initial setup

#### Network Requirements
- **For Development:** The system runs on your local computer (localhost)
- **For Production:** You'll need a server or cloud hosting service
- **Ports:** The system uses port 8000 by default (can be changed if needed)

### Installation Steps (Simple Version)

1. **Install Python** — Download and install Python from python.org
2. **Set up MongoDB** — Either create a free cloud database on MongoDB Atlas or install MongoDB locally
3. **Download the system files** — Get all the code files into a folder on your computer
4. **Install the required libraries** — Open a command window in the project folder and type:
   ```
   pip install -r requirements.txt
   ```
5. **Create the configuration file** — Make a file called `.env` in the project folder with your database connection details
6. **Start the system** — Type this command:
   ```
   uvicorn main:app --reload
   ```
7. **Access the system** — Open a web browser and go to `http://localhost:8000/docs`

### Configuration File (.env)

You need to create a file called `.env` in the main project folder with these three pieces of information:

```
CONNECTION_STRING=your_mongodb_connection_string_here
DB_NAME=your_database_name_here
SUGAR_VALUE=your_secret_key_here
```

**What each line means:**
- **CONNECTION_STRING** — The address of your MongoDB database
- **DB_NAME** — The name you want to give your database (e.g., "mocscan_db")
- **SUGAR_VALUE** — A secret password used to create security passes (can be any random text, keep it secret!)

### Optional Tools (Helpful but not required)

| Tool | What it's for |
|---|---|
| Postman or Insomnia | Testing the system's features without building a frontend |
| MongoDB Compass | A visual tool for viewing and managing your database |
| VS Code or PyCharm | Code editors that make it easier to view and edit the system files |
| Git | Version control to track changes to the code |

---

## 3. Who Uses This System?

There are three types of people in this system:

### Super Admin
- The highest authority in the system.
- There is typically only one Super Admin.
- Can create, edit, and remove Admins.
- Can see everything — all admins, all operators, all tasks, all reports.
- Cannot be deleted by anyone.

### Admin
- A manager who works under the Super Admin.
- Can create and manage their own Operators.
- Can assign scanning tasks to their Operators.
- Can only see data related to their own Operators — they cannot see other Admins' data.
- Can have limited permissions (for example, some Admins may only be allowed to view data, not delete it).

### Operator
- The person who physically scans documents.
- Does not log in through this admin panel — they use a separate scanning application.
- Gets assigned tasks by an Admin.
- Their progress is tracked through task statuses.

---

## 4. The Big Picture

Here is the overall flow of how the system works from start to finish:

```
Super Admin logs in
        │
        ▼
Super Admin creates Admin accounts
        │
        ▼
Admin logs in
        │
        ▼
Admin creates Operator accounts
        │
        ▼
Admin creates Scanning Tasks and assigns them to Operators
        │
        ▼
Operators scan documents and update task status
(via the scanning app — not this admin panel)
        │
        ▼
Admin / Super Admin monitors progress on the Dashboard
        │
        ▼
Admin / Super Admin views Booklet data and Reports
```

---

## 5. All Routes — What Each One Does

A "route" is simply an address the frontend calls to ask the system to do something — like logging in, fetching a list, or saving new data. Think of routes like doors in a building: each door leads to a specific room that does a specific job.

Below is every route in the system explained in plain language, grouped by what area they belong to.

---

### Login & Registration Routes

These two routes are the only ones that do **not** require you to be logged in first.

| Address | Action | What it does |
|---|---|---|
| `/admin/login` | Send email & password | Checks your credentials and gives you a pass (token) to use the rest of the system |
| `/admin/registerAdmin` | Send new admin details | Creates a brand new Admin account — only a Super Admin can use this |

---

### Admin Management Routes

These routes are for managing Admin accounts. Most of them are restricted to Super Admin only.

| Address | Action | What it does | Who can use it |
|---|---|---|---|
| `/admin/getall` | Fetch list | Returns a list of all Admin accounts. Super Admin sees everyone; a regular Admin sees only their own profile | Super Admin & Admin |
| `/admin/getid/{id}` | Fetch one | Returns the full details of one specific Admin by their ID | Super Admin only |
| `/admin/edit/{id}` | Update | Changes an Admin's name, role, permissions, or password | Super Admin only |
| `/admin/delete/{id}` | Remove | Permanently deletes an Admin account. Super Admin accounts cannot be deleted | Super Admin only |

> `{id}` means you replace that part with the actual ID of the admin you want to look up, edit, or delete.

---

### Operator Management Routes

These routes are for managing Operator accounts.

| Address | Action | What it does | Who can use it |
|---|---|---|---|
| `/operator/createoperator` | Create | Registers a new Operator account and links them to the Admin who created them | Admin & Super Admin |
| `/operator/getAllOperator` | Fetch list | Returns a paginated list of Operators. Super Admin sees all; Admin sees only their own Operators | Admin & Super Admin |
| `/operator/get/{id}` | Fetch one | Returns the full details of one specific Operator by their ID | Admin & Super Admin |
| `/operator/edit/{id}` | Update | Changes an Operator's name, password, or assigned admin. Email cannot be changed | Admin & Super Admin |
| `/operator/delete/{id}` | Remove | Permanently deletes an Operator account | Admin & Super Admin |

---

### Task Management Routes

These routes are for creating and managing scanning tasks assigned to Operators.

| Address | Action | What it does | Who can use it |
|---|---|---|---|
| `/tasks/create/{operatorId}` | Create | Creates one or more scanning tasks and assigns them all to the specified Operator | Admin & Super Admin |
| `/tasks/getAllTasks` | Fetch list | Returns a paginated list of all tasks. Super Admin sees all; Admin sees only tasks for their Operators | Admin & Super Admin |
| `/tasks/get/{task_id}` | Fetch one | Returns the full details of one specific task, including the name of the Operator it belongs to | Admin & Super Admin |
| `/tasks/edit/{task_id}` | Update | Changes any detail of a task — description, format, deadline, scan settings, etc. | Admin & Super Admin |
| `/tasks/delete/{task_id}` | Remove | Permanently deletes a task and also removes it from the Operator's task list | Admin & Super Admin |

> When you create tasks using `/tasks/create/{operatorId}`, you replace `{operatorId}` with the ID of the Operator you want to assign the tasks to.

---

### Dashboard Route

This route powers the main summary screen.

| Address | Action | What it does | Who can use it |
|---|---|---|---|
| `/dashboard/totalDetails` | Fetch summary | Returns total counts of operators, tasks, admins, and a breakdown of task statuses (pending, in progress, completed), plus the 5 most recently updated tasks | Admin & Super Admin |

---

### Booklet Route

This route powers the booklet tracking screen.

| Address | Action | What it does | Who can use it |
|---|---|---|---|
| `/booklet/getBookletData` | Fetch list | Returns a paginated list of tasks enriched with the Operator name, Admin name, and the uploaded scanned file link (if available) | Admin & Super Admin |

---

### Reports Route

This route powers the full analytics and reporting screen.

| Address | Action | What it does | Who can use it |
|---|---|---|---|
| `/reports/reportAndAnalysis` | Fetch full report | Returns a detailed breakdown covering task summary, per-operator performance, booklet progress, file format usage, and (for Super Admin only) a per-admin performance report | Admin & Super Admin |

---

### Quick Reference — All Routes at a Glance

```
LOGIN & REGISTRATION
  POST   /admin/login                     → Log in and get a pass
  POST   /admin/registerAdmin             → Create a new Admin account

ADMIN MANAGEMENT
  GET    /admin/getall                    → List all admins
  GET    /admin/getid/{id}                → Get one admin by ID
  PUT    /admin/edit/{id}                 → Edit an admin
  DELETE /admin/delete/{id}               → Delete an admin

OPERATOR MANAGEMENT
  POST   /operator/createoperator         → Create a new operator
  GET    /operator/getAllOperator          → List all operators
  GET    /operator/get/{id}               → Get one operator by ID
  PUT    /operator/edit/{id}              → Edit an operator
  DELETE /operator/delete/{id}            → Delete an operator

TASK MANAGEMENT
  POST   /tasks/create/{operatorId}       → Create tasks for an operator
  GET    /tasks/getAllTasks                → List all tasks
  GET    /tasks/get/{task_id}             → Get one task by ID
  PUT    /tasks/edit/{task_id}            → Edit a task
  DELETE /tasks/delete/{task_id}          → Delete a task

DASHBOARD
  GET    /dashboard/totalDetails          → Get summary counts

BOOKLETS
  GET    /booklet/getBookletData          → Get booklet tracking data

REPORTS
  GET    /reports/reportAndAnalysis       → Get full analytics report
```

---

## 6. Security — How the System Knows Who You Are

Every time someone tries to use the system, the system needs to verify their identity. Here is how that works in plain terms:

### Step 1 — Login
When you log in with your email and password, the system checks if your details are correct. If they are, it gives you a special **pass** (called a token). Think of it like a temporary ID card.

### Step 2 — Using the Pass
Every time you make a request after logging in, you must show this pass. The system reads the pass, figures out who you are, what your role is, and what you are allowed to do.

### Step 3 — Checking Permissions
The system checks two things:
1. **Are you the right role?** — For example, only a Super Admin can create or delete other Admins.
2. **Do you have the right permission?** — For example, an Admin with "Read Only" access cannot delete anything.

### Step 4 — Pass Expiry
The pass expires after **1 day**. After that, you need to log in again to get a new one.

### What happens if something is wrong?

| Situation | What the system says |
|---|---|
| You forgot to include your pass | "Token not present" |
| Your pass has expired | "Token has expired" |
| Your pass is fake or corrupted | "Invalid token" |
| Your account no longer exists | "No user found" |
| You are not the right role | "Access denied" |
| You do not have the right permission | "You do not have permission" |

### Public pages (no pass needed)
- The **Login page** — obviously, you need to log in before you have a pass.
- The **Register Admin page** — but this is still protected by role (Super Admin only).

---

## 7. Workflow 1 — Logging In

This is the starting point for every Admin and Super Admin.

```
User enters email + password
            │
            ▼
System checks if the email exists in the database
            │
     ┌──────┴──────┐
   Found         Not Found
     │               │
     ▼               ▼
System checks    Returns error:
the password     "email not found"
     │
  ┌──┴──┐
Correct  Wrong
  │        │
  ▼        ▼
System   Returns error:
creates  "password is wrong"
a pass
  │
  ▼
Returns the pass + user's name + email to the frontend
```

After a successful login, the frontend stores the pass and sends it with every future request.

---

## 8. Workflow 2 — Managing Admins

Only the **Super Admin** can manage Admin accounts (except viewing their own profile).

### Creating a New Admin

```
Super Admin fills in:
  - Name
  - Email
  - Password
  - Role (e.g. "Admin")
  - Permissions (what they are allowed to do)
            │
            ▼
System checks if the email is already used
            │
     ┌──────┴──────┐
  Already used    Not used
     │               │
     ▼               ▼
Returns error    Password is scrambled
"Email already   for security, then
registered"      the account is saved
                     │
                     ▼
              Returns: "Registered successfully"
```

### Permission Levels When Creating an Admin

When creating an Admin, the Super Admin chooses what that Admin is allowed to do:

| Permission Name | What it means |
|---|---|
| All | Can do everything — view, create, edit, delete |
| Read | Can only view data, cannot change anything |
| Write | Can create and edit, but cannot delete |
| Delete | Can only delete things |
| Read & Edit | Can view and make changes, but cannot delete |
| Read & Delete | Can view and delete, but cannot create new things |

### Viewing All Admins

- Super Admin sees a list of all Admins (Super Admin accounts are hidden from the list).
- Regular Admin sees only their own account in the list.
- The list supports searching by name or email, and shows results in pages.
- Passwords are never shown.

### Editing an Admin

Super Admin can update an Admin's name, role, permissions, or password at any time.

### Deleting an Admin

Super Admin can delete any Admin account. Super Admin accounts cannot be deleted.

---

## 9. Workflow 3 — Managing Operators

Admins create and manage Operators. Super Admin can see all Operators across the system.

### Creating a New Operator

```
Admin fills in:
  - Operator's name
  - Operator's email
  - Password
  - Assigned Admin name (which admin this operator belongs to)
            │
            ▼
System checks if the email is already used
            │
     ┌──────┴──────┐
  Already used    Not used
     │               │
     ▼               ▼
Returns error    Password is scrambled,
"operator with   operator is saved with
this email       a link back to the Admin
already exists"  who created them
                     │
                     ▼
              Returns: "operator created successfully"
```

The system automatically records which Admin created the Operator, so the Admin can always see their own Operators.

### Viewing Operators

- **Super Admin** sees all Operators in the system, along with who created them and how many tasks they have.
- **Admin** sees only Operators they created or that are assigned to them.
- The list shows each Operator's name, email, assigned admin, creation date, and task count.

### Editing an Operator

An Admin can update an Operator's name, password, or assigned admin. The email address **cannot be changed** once set.

### Deleting an Operator

An Admin can delete an Operator. This removes the Operator from the system entirely.

---

## 10. Workflow 4 — Managing Scanning Tasks

Tasks are the core of the system. A task represents a specific scanning job that an Operator needs to complete.

### Creating Tasks

```
Admin selects an Operator
Admin fills in task details:
  - Task name
  - Description (what needs to be scanned)
  - Booklet code (which booklet this belongs to)
  - Number of pages
  - File format (PDF, JPG, PNG, etc.)
  - Where to save (local storage or cloud)
  - Scan type (single page or double page)
  - Deadline (optional)
  - Scan settings: resolution, DPI, crop, deskew, color mode, bit size (all optional)
            │
            ▼
Multiple tasks can be created at once for the same Operator
            │
            ▼
All tasks are saved and linked to that Operator
            │
            ▼
Returns the list of created task IDs
```

### Task Statuses

Every task goes through these stages:

```
pending  ──►  in_progress  ──►  completed
```

- **Pending** — The task has been created but the Operator has not started yet.
- **In Progress** — The Operator has started scanning.
- **Completed** — The scanning is done.

> Note: Status updates are made by the Operator through the scanning application, not through this admin panel.

### Viewing Tasks

- **Super Admin** sees all tasks across the entire system.
- **Admin** sees only tasks that belong to their Operators.
- Each task in the list shows the task details plus the name of the Operator it belongs to.

### Editing a Task

An Admin can update any detail of a task — description, format, deadline, scan settings, etc.

### Deleting a Task

When a task is deleted:
1. The task is removed from the tasks list.
2. The task is also removed from the Operator's task list, keeping everything clean and consistent.

---

## 11. Workflow 5 — Dashboard

The Dashboard gives a quick summary of everything happening in the system.

### What the Dashboard Shows

```
Admin / Super Admin opens the Dashboard
            │
            ▼
System counts and returns:
  ┌─────────────────────────────────────┐
  │  Total number of Operators          │
  │  Total number of Tasks              │
  │  Total number of Admins             │
  │  Tasks that are Pending             │
  │  Tasks that are In Progress         │
  │  Tasks that are Completed           │
  │  5 most recently updated tasks      │
  └─────────────────────────────────────┘
```

### Scoping by Role

- **Super Admin** sees the numbers for the entire system.
- **Admin** sees numbers only for their own Operators and tasks.
- The Admin count always excludes Super Admin accounts.

---

## 12. Workflow 6 — Booklets

The Booklets section gives a detailed view of tasks organized around the physical booklets being scanned.

### What Booklet Data Shows

Each entry in the booklet view combines information from multiple places:

```
A Task record
    +
The Operator who is scanning it
    +
The Admin who manages that Operator
    +
The uploaded scanned file (if the Operator has already uploaded it)
            │
            ▼
Combined into one easy-to-read record showing:
  - Booklet code
  - Task name and description
  - Number of pages
  - File format and save location
  - Deadline and current status
  - Operator name
  - Admin name
  - Link to the uploaded file (or empty if not yet uploaded)
```

This view is useful for tracking which booklets have been scanned and which ones still need work.

---

## 13. Workflow 7 — Reports & Analysis

The Reports section provides a deep analytical view of the entire operation.

### What the Report Contains

#### Task Report
A summary of all tasks:
- How many are total, pending, in progress, completed, and overdue.
- A breakdown per Operator showing how many tasks each one has and their completion rate (as a percentage).

> A task is considered **overdue** if its deadline has passed and it is still pending or in progress.

#### Operator Report
A summary of all Operators:
- How many Operators are active (have at least one task).
- How many Operators are idle (have no tasks assigned).
- For each Operator: their task counts, completion rate, and whether they are idle.

#### Booklet Report
A summary organized by booklet code:
- How many pages and tasks each booklet has.
- What file formats are being used.
- How many tasks have had files uploaded vs. not yet uploaded.
- A breakdown of all file formats used across all tasks.
- A breakdown of save locations (local vs. cloud).

#### Admin Report *(Super Admin only)*
A summary of each Admin's activity:
- How many Operators they manage.
- How many tasks their Operators have in total.
- How many of those tasks are completed vs. pending.

This section only appears when a Super Admin is viewing the report. Regular Admins do not see this section.

### Scoping by Role

Just like the Dashboard, the report is scoped:
- **Super Admin** sees data for the entire system.
- **Admin** sees data only for their own Operators and tasks.

---

## 14. What Each Role Can and Cannot Do

### Super Admin

| Action | Allowed? |
|---|---|
| Log in | ✅ Yes |
| Create new Admin accounts | ✅ Yes |
| View all Admins | ✅ Yes |
| Edit any Admin | ✅ Yes |
| Delete any Admin | ✅ Yes |
| Delete a Super Admin account | ❌ No |
| Create Operators | ✅ Yes |
| View all Operators | ✅ Yes |
| Edit / Delete any Operator | ✅ Yes |
| Create / View / Edit / Delete Tasks | ✅ Yes |
| View Dashboard (full system) | ✅ Yes |
| View Booklets (all) | ✅ Yes |
| View Reports (full, including Admin report) | ✅ Yes |

### Admin

| Action | Allowed? |
|---|---|
| Log in | ✅ Yes |
| Create new Admin accounts | ❌ No |
| View Admin list | ✅ Yes (own profile only) |
| Edit / Delete other Admins | ❌ No |
| Create Operators | ✅ Yes |
| View Operators | ✅ Yes (own Operators only) |
| Edit / Delete Operators | ✅ Yes (own Operators only) |
| Create / View / Edit / Delete Tasks | ✅ Yes (own Operators' tasks only) |
| View Dashboard | ✅ Yes (own data only) |
| View Booklets | ✅ Yes (own data only) |
| View Reports | ✅ Yes (own data only, no Admin report section) |

> Note: An Admin's ability to create, edit, or delete things also depends on the specific permissions assigned to them when their account was created. For example, an Admin with "Read Only" permission cannot create or delete anything even within their own scope.

---

## 15. How Data Is Connected

Understanding how the different pieces of data relate to each other helps explain why things work the way they do.

```
Super Admin
    │
    │ creates
    ▼
  Admin  ──────────────────────────────────┐
    │                                      │
    │ creates                              │ is assigned to
    ▼                                      │
 Operator ◄────────────────────────────────┘
    │
    │ is assigned
    ▼
  Tasks (many tasks per Operator)
    │
    │ when completed, produces
    ▼
 Document (the uploaded scanned file)
```

- One **Super Admin** can create many **Admins**.
- One **Admin** can create and manage many **Operators**.
- One **Operator** can have many **Tasks**.
- Each **Task** can have one **Document** (the scanned file uploaded by the Operator).
- An Operator is linked to an Admin both by who created them (`createdBy`) and by the assigned admin name (`assignedadmin`). This means an Admin can see Operators they created as well as Operators that were assigned to them by name.

---

## 16. Common Scenarios — Step by Step

### Scenario A: Setting Up the System for the First Time

1. The Super Admin account is created directly in the database (first-time setup).
2. Super Admin logs in and receives their pass.
3. Super Admin creates Admin accounts, choosing appropriate permissions for each.
4. Admins receive their login credentials.

### Scenario B: An Admin Onboards a New Operator

1. Admin logs in.
2. Admin goes to the Operators section and creates a new Operator with a name, email, and password.
3. The Operator account is saved and linked to that Admin.
4. The Operator can now log in to the scanning application using their credentials.

### Scenario C: Assigning Scanning Work

1. Admin logs in.
2. Admin selects an Operator from their list.
3. Admin creates one or more tasks for that Operator, specifying the booklet code, number of pages, file format, deadline, and any scan settings.
4. The tasks appear in the Operator's task list in the scanning application.
5. The Operator starts scanning and updates the task status to "In Progress", then "Completed" when done.

### Scenario D: Monitoring Progress

1. Admin logs in and opens the Dashboard.
2. Dashboard shows how many tasks are pending, in progress, and completed for their Operators.
3. Admin can go to the Tasks section to see the full list and check individual task details.
4. Admin can open the Booklets section to see which booklets have been fully scanned and which ones still have pending tasks.

### Scenario E: Super Admin Reviews Overall Performance

1. Super Admin logs in and opens the Reports section.
2. The report shows a full breakdown of all tasks across the system — how many are done, how many are overdue, and how each Operator is performing.
3. The Admin Report section shows how each Admin's team is performing — how many Operators they manage and how many tasks have been completed under them.
4. Super Admin can use this information to identify bottlenecks, idle Operators, or overdue work.

### Scenario F: Removing an Admin Who Left the Company

1. Super Admin logs in.
2. Super Admin goes to the Admin list and finds the Admin who left.
3. Super Admin clicks delete — the Admin account is removed from the system.
4. The Admin can no longer log in.

> Note: Deleting an Admin does not automatically delete their Operators or tasks. Those remain in the system and can be reassigned if needed.
