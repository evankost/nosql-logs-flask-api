# NoSQL-LOGS: Log Management & Analytics API

A REST API built with Flask and MongoDB for managing server logs (HDFS and Web) and recording administrator upvotes. The system uses a layered architecture to separate API routing, business logic, and data access. It includes a Java utility for generating synthetic test data.

---

## Technical Stack

* **API Framework**: Flask (Python 3.x)
* **Database**: MongoDB (utilizing Aggregation Framework & Compound Indexing)
* **Data Generation**: Java 8+ (Maven, `java-faker`, `mongo-java-driver`)
* **Architecture**: Layered MVC-style (API Layer → Service Layer → Data Access Layer)

---

## 1. Configuration: Environment Variables

To ensure security, this project does not hardcode database credentials. You must set environment variables before running either the Data Generator or the API.

### **Step A: For the Java Data Generator**

The Java application reads credentials directly from the terminal session. You must run these commands in the terminal window **before** executing Maven.

**Option 1: Windows Command Prompt (CMD)**

```cmd
set MONGO_USER=root
set MONGO_PASS=root
set MONGO_HOST=localhost
set MONGO_PORT=27017

```

**Option 2: Windows PowerShell**

```powershell
$env:MONGO_USER="root"
$env:MONGO_PASS="root"
$env:MONGO_HOST="localhost"
$env:MONGO_PORT="27017"

```

### **Step B: For the Flask API**

The Python application uses the `python-dotenv` library to read a file named `.env`.

**Run this command once in the root directory to create the file:**

```cmd
(echo MONGO_USER=root && echo MONGO_PASS=root && echo MONGO_HOST=localhost && echo MONGO_PORT=27017) > .env

```

---

## 2. Installation & Execution

### **Part 1: Database Initialization (Java)**

The `FakerData` utility populates the database with 3,000 synthetic administrators and simulates heavy upvote activity (200-1000 votes per admin).

1. Open your terminal.
2. Set the variables (see **Step A** above).
3. Run the generator:

```bash
cd FakerData
mvn clean compile exec:java -Dexec.mainClass="com.mycompany.fakerdata.FakerData"

```

### **Part 2: REST API (Python)**

Once the database is populated, start the Flask server.

1. Open a new terminal.
2. Navigate to the project root.
3. Activate your virtual environment and install dependencies:

```bash
.\Scripts\activate
pip install flask pymongo pytz python-dotenv

```

4. Run the application:

```bash
python NoSQL_LOGS/nosql_logsapi.py

```

*The API will be accessible at: `http://localhost:80*`

---

## 3. API Endpoints

The API supports CRUD operations and 11 specialized analytical queries implemented via MongoDB Aggregation Pipelines.

### **Analytical Queries**

| Method | Endpoint | Description |
| --- | --- | --- |
| **GET** | `/type_logs` | **Log Distribution**: Counts total logs per type (HDFS/Web) within a specific time range. |
| **GET** | `/type_day_logs` | **Daily Traffic**: Calculates the number of requests per day for a specific log type. |
| **GET** | `/source_logs` | **Source IP Analysis**: Finds the 3 most common log entries per Source IP for a specific day. |
| **GET** | `/http_methods` | **Method Usage**: Identifies the two least common HTTP methods (e.g., PUT, DELETE) in a time range. |
| **GET** | `/referer_resources` | **Referer Analysis**: Finds referers that have requested more than one unique resource. |
| **GET** | `/blocks_sync` | **HDFS Sync**: Identifies blocks that were 'replicated' and 'served' on the same day. |
| **GET** | `/top_upvoted` | **Popularity**: Retrieves the top 50 most upvoted logs for a specific day. |
| **GET** | `/active_admins` | **User Activity**: Finds the top 50 administrators based on total upvotes cast. |
| **GET** | `/sourceipadmin` | **Diversity Tracking**: Finds admins who upvoted logs from the highest number of unique Source IPs. |
| **GET** | `/emailused` | **Integrity Check**: Detects if a single email address is associated with multiple distinct usernames. |
| **GET** | `/blockadmin` | **Block History**: Retrieves all HDFS Block IDs upvoted by a specific administrator. |

### **Log Management (CRUD)**

| Method | Endpoint | Description |
| --- | --- | --- |
| **GET** | `/logs` | Retrieve logs with pagination (page/limit). |
| **POST** | `/logs` | Insert a new log entry (Web or HDFS). |
| **PUT** | `/logs/<id>` | Update an existing log entry. |
| **DELETE** | `/logs/<id>` | Delete a log (Cascades delete to admin upvotes). |
| **PUT** | `/logs/<id>/upvote` | Cast an upvote (Updates both Log and Admin collections). |
| **DELETE** | `/logs/<id>/upvote` | Remove an upvote. |

### **Administrator Management**

| Method | Endpoint | Description |
| --- | --- | --- |
| **GET** | `/administrators` | Retrieve administrators with pagination. |
| **POST** | `/administrators` | Register a new administrator. |
| **PUT** | `/administrators/<username>` | Update administrator profile. |
| **DELETE** | `/administrators/<username>` | Delete administrator (Cascades delete to log upvotes). |

---

## 4. Database Schema

The database utilizes two collections with bidirectional referencing to optimize read speeds for the analytical queries.

### **Collection: `logs**`

Stores polymorphic data. Fields depend on the `type` (HDFS vs HTTP).

```json
{
  "_id": "ObjectId",
  "timestamp": "ISODate",
  "type": "String",         // "HDFS" or "HTTP"
  "specific_type": "String", // e.g., "replicate", "GET"
  "sourceip": "String",
  "blockid": "Long",        // HDFS only
  "destinationip": ["String"], // Array, HDFS only
  "http_status": "Int",     // HTTP only
  "upvotes": [              // Embedded Array
    { "username": "String", "email": "String", "phonenumber": "String" }
  ]
}

```

### **Collection: `administrators**`

Stores user profiles and their voting history.

```json
{
  "_id": "ObjectId",
  "username": "String",     // Indexed, Unique
  "email": "String",
  "firstname": "String",
  "lastname": "String",
  "upvotedlogs": [          // Embedded Array
    { "log_id": "ObjectId", "sourceip": "String", "blockid": "Long" }
  ]
}

```

---

## 5. Project Structure

```text
nosql-logdb-main/
├── NoSQL_LOGS/               # Flask Application Source
│   ├── nosql_logsapi.py      # Application Entry Point & Route Definitions
│   ├── configapi.py          # Database Connection Settings
│   ├── logservice.py         # Business Logic: Logs
│   ├── logdata.py            # Data Access: Logs (CRUD)
│   ├── administratorservice.py # Business Logic: Admins
│   ├── administratordata.py    # Data Access: Admins (CRUD)
│   ├── upvoteservice.py      # Logic: Bidirectional Upvote Sync
│   ├── queryservice.py       # Logic: Analytical Queries formatting
│   └── querydata.py          # Data Access: Aggregation Pipelines
├── FakerData/                # Java Data Generator
│   ├── pom.xml               # Maven Project Configuration
│   └── src/main/java/.../FakerData.java # Data Generation Logic
├── .env.example              # Example environment configuration
└── README.md                 # Project Documentation

```

## License

This project is licensed under the MIT License.