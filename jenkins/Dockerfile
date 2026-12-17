# Jenkins LTS (Java 21) + Python i make, żeby agent wbudowany mógł budować projekt.
FROM jenkins/jenkins:lts-jdk21

USER root
RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 python3-venv python3-pip make git \
 && rm -rf /var/lib/apt/lists/*
USER jenkins

# Wtyczki instalowane deklaratywnie (bez klikania w kreatorze)
COPY plugins.txt /usr/share/jenkins/ref/plugins.txt
RUN jenkins-plugin-cli --plugin-file /usr/share/jenkins/ref/plugins.txt

# Configuration as Code: użytkownik, uprawnienia i zadanie pipeline tworzą się same
COPY casc.yaml /var/jenkins_home/casc.yaml
ENV CASC_JENKINS_CONFIG=/var/jenkins_home/casc.yaml \
    JAVA_OPTS="-Djenkins.install.runSetupWizard=false"
