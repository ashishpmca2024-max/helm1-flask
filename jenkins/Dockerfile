
# Get Docker CLI from the official Docker CLI image
FROM docker:27-cli AS docker-cli

# Jenkins base image
FROM jenkins/jenkins:lts-jdk21

USER root

# Copy only Docker CLI, not Docker daemon
COPY --from=docker-cli /usr/local/bin/docker /usr/local/bin/docker

# Install Python and Git dependencies
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    python3-venv \
    git \
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

USER jenkins
