FROM mcr.microsoft.com/devcontainers/python:3.11

# تثبيت الأدوات الأساسية والاعتماديات
RUN apt-get update && export DEBIAN_FRONTEND=noninteractive \
    && apt-get -y install --no-install-recommends \
    nmap \
    git \
    curl \
    wget \
    unzip \
    && apt-get clean

# تثبيت Go (مطلوب لأدوات مثل Nuclei)
RUN curl -LO https://go.dev/dl/go1.21.1.linux-amd64.tar.gz \
    && tar -C /usr/local -xzf go1.21.1.linux-amd64.tar.gz \
    && rm go1.21.1.linux-amd64.tar.gz
ENV PATH="/usr/local/go/bin:$PATH"

# تثبيت Nuclei
RUN go install -v github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest \
    && mv /root/go/bin/nuclei /usr/local/bin/