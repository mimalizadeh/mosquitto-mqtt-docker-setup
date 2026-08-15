# Eclipse Mosquitto MQTT v5 Docker Setup

A production-ready Docker Compose configuration for **Eclipse Mosquitto (v2.0.18)**, configured specifically for MQTT v5 development and testing environments.

## Features

- **Mosquitto v2.0.18**: Latest stable release with full MQTT v5 support.
- **Persistent Storage**: Docker volumes for data and logs to prevent data loss across container restarts.
- **Isolated Network**: Custom bridge network (`mqtt5-network`) for secure container communication.
- **Easy Authentication**: Streamlined process for creating and securing user credentials directly within the running container.
- **Auto-Restart**: Configured with `restart: unless-stopped` for high availability.

## Prerequisites

- [Docker](https://www.docs.docker.com/get-docker/)
- [Docker Compose V2](https://docs.docker.com/compose/install/)

## Project Structure
d
```text
├── config/
│   └── mosquitto.conf    # Mosquitto configuration file
├── docker-compose.yml
└── README.md
```

## Quick Start & Authentication

1. **Clone the repository and set up the config:**
   ```bash
   git clone https://github.com/mimalizadeh/mosquitto-mqtt-docker-setup.git
   cd mosquitto-mqtt-docker-setup
   ```
   Ensure you have a `mosquitto.conf`  and `mosquitto.passwd` file inside the `config/` directory with the following minimal configuration:
   ```conf
   listener 1883
   allow_anonymous false
   password_file /mosquitto/config/mosquitto.passwd
   persistence true
   persistence_location /mosquitto/data/
   log_dest file /mosquitto/log/mosquitto.log
   ```

2. **Start the container:**
   ```bash
   docker compose up -d
   ```

3. **Generate the password file and user:**
   Replace `admin` with your desired username. You will be prompted to enter and confirm the password.
   ```bash
   docker compose exec mqtt5 mosquitto_passwd -c /mosquitto/config/mosquitto.passwd admin
   ```
   *(Note: Omit the `-c` flag if you are adding subsequent users, as `-c` overwrites the file).*

4. **Secure the password file:**
   Mosquitto v2+ strictly requires secure permissions. Run the following to fix ownership and access rights:
   ```bash
   docker compose exec mqtt5 chmod 0700 /mosquitto/config/mosquitto.passwd
   docker compose exec mqtt5 chown root:root /mosquitto/config/mosquitto.passwd
   ```

5. **Apply changes:**
   ```bash
   docker compose restart mqtt5
   ```

## Ports

- **1883**: Default MQTT unencrypted port.