FROM maven:3.9-eclipse-temurin-17 AS build
WORKDIR /app
COPY pom.xml .
COPY src ./src
RUN mvn -q -DskipTests package
FROM eclipse-temurin:17-jre
WORKDIR /app
COPY --from=build /app/target/ci-quality-gate-sim-1.0.0.jar app.jar
ENV PORT=8080 APP_VERSION=v2 LOGIN_BUG=true
EXPOSE 8080
CMD ["java","-XX:MaxRAMPercentage=75","-jar","app.jar"]
