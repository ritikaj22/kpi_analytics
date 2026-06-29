# KPI Analytics Application

A Python CLI and Flask REST API application for querying telecom KPI data.

---

## Project Structure

```text
kpi_analytics/
├── data/
│   └── dataset.csv
├── src/
│   ├── main.py
│   ├── analytics.py
│   ├── api.py
│   ├── config.py
│   └── utils.py
├── logs/
│   └── app.log
├── screenshots/
    └──Screenshots.pdf
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

# Local Setup

## Requirements

- Python 3.10+
- Git

## Installation

```bash
cd kpi_analytics

python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
# source venv/bin/activate

pip install -r requirements.txt
```

---

# Running the Application

## Run CLI

```bash
python src/main.py
```

## Run REST API

```bash
python src/api.py
```

The API runs at:

```
http://localhost:5000
```

---

# Docker Setup (Bonus)

Build the Docker image and start the application:

```bash
docker compose up --build
```

Stop the container:

```bash
docker compose down
```

---

# AWS EC2 Deployment

## 1. Launch EC2 Instance

- Launch an **Amazon Linux 2023** EC2 instance.
- Instance Type: **t3.micro**
- Create or select a key pair.
- Configure the Security Group:
  - SSH (Port 22) → My IP
  - Custom TCP (Port 5000) → My IP
- Note the Public IPv4 address.

---

## 2. Connect to the EC2 Instance

```bash
ssh -i "C:\Users\<username>\Downloads\my-key.pem" ec2-user@<EC2_PUBLIC_IP>
```

---

## 3. Install Python

```bash
sudo dnf install python3 python3-pip -y
```

---

## 4. Transfer the Project

```bash
scp -i "C:\Users\<username>\Downloads\my-key.pem" -r "D:\kpi_analytics_with_data\kpi_analytics" ec2-user@<EC2_PUBLIC_IP>:~
```

This command transfers the complete project including the dataset, source code, Docker files and requirements.

---

## 5. Install Dependencies

```bash
cd ~/kpi_analytics

python3 -m venv venv

source venv/bin/activate

pip install -r requirements.txt
```

---

## 6. Run the Application

Run the CLI:

```bash
python src/main.py
```

Run the REST API:

```bash
python src/api.py
```

The API will be available at:

```
http://<EC2_PUBLIC_IP>:5000
```

---

# API Endpoints

## GET `/kpis`

Returns all KPI names.

```bash
curl http://localhost:5000/kpis
```

---

## GET `/kpi?name=&tech=&circle=`

Returns the KPI value for the specified KPI name, technology and circle.

```bash
curl "http://localhost:5000/kpi?name=Radio+Network+Availability+-+Customer+Perceived&tech=2G&circle=APR"
```

---

## GET `/kpis/suggest?q=`

Returns KPI name suggestions.

```bash
curl "http://localhost:5000/kpis/suggest?q=radio"
```

---

## GET `/technologies`

Returns all available technologies.

```bash
curl http://localhost:5000/technologies
```

---

## GET `/circles`

Returns all available telecom circles.

```bash
curl http://localhost:5000/circles
```

---

## GET `/health`

Health check endpoint.

```bash
curl http://localhost:5000/health
```