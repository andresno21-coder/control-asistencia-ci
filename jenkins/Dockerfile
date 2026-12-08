# Jenkins con el cliente de Docker, los complementos del proyecto y la
# configuracion como codigo (usuario administrador y tarea ya creados).
FROM jenkins/jenkins:lts-jdk17

USER root

# Opcional: certificado del antivirus o proxy que inspecciona el trafico HTTPS.
# Si el "secret" esta vacio no hace nada (ver README, "Problemas conocidos").
RUN --mount=type=secret,id=ca_cert,required=false \
    if [ -s /run/secrets/ca_cert ]; then \
      cp /run/secrets/ca_cert /usr/local/share/ca-certificates/local-ca.crt && \
      update-ca-certificates && \
      awk '/BEGIN CERTIFICATE/{c=""} {c=c $0 "\n"} /END CERTIFICATE/{u=c} END{printf "%s", u}' \
        /run/secrets/ca_cert > /tmp/ultimo.pem && \
      keytool -importcert -noprompt -trustcacerts -cacerts -storepass changeit \
        -alias local-ca -file /tmp/ultimo.pem && \
      rm /tmp/ultimo.pem; \
    fi

# Cliente de Docker y Docker Compose (el motor es el del equipo, por el socket)
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl gnupg && \
    install -m 0755 -d /etc/apt/keyrings && \
    curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc && \
    echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/debian $(. /etc/os-release && echo $VERSION_CODENAME) stable" \
      > /etc/apt/sources.list.d/docker.list && \
    apt-get update && \
    apt-get install -y --no-install-recommends docker-ce-cli docker-compose-plugin docker-buildx-plugin && \
    rm -rf /var/lib/apt/lists/*

COPY plugins.txt /usr/share/jenkins/ref/plugins.txt
RUN jenkins-plugin-cli --plugin-file /usr/share/jenkins/ref/plugins.txt

COPY casc.yaml /var/jenkins_conf/casc.yaml
ENV CASC_JENKINS_CONFIG=/var/jenkins_conf/casc.yaml
ENV JAVA_OPTS="-Djenkins.install.runSetupWizard=false"
