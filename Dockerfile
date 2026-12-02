# Multi-stage Dockerfile for deploying SIGIT-Lab v1.0.0 on Render / Railway / Fly.io
FROM maven:3.9.6-eclipse-temurin-17 AS build
WORKDIR /app
COPY trunk/pom.xml ./pom.xml
COPY trunk/src ./src
RUN mvn -B -DskipTests package

FROM eclipse-temurin:17-jre-jammy
WORKDIR /app
RUN useradd --create-home --shell /bin/bash sigit && mkdir -p /app/data && chown -R sigit:sigit /app
COPY --from=build /app/target/sigit-lab-1.0.0.jar /app/sigit-lab.jar
USER sigit
ENV PORT=8080
EXPOSE 8080
ENTRYPOINT ["sh", "-c", "java -Dserver.port=${PORT} -Dspring.datasource.url=jdbc:h2:file:/app/data/sigitlab;AUTO_SERVER=FALSE -jar /app/sigit-lab.jar"]
