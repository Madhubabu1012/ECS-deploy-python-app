# Python FastAPI application for AWS ECS Fargate

This is a Python replacement for the supplied Java Spring Boot sample. It preserves the original `/demo/data` endpoint and text, and provides a compatible `/actuator/health` path for ECS health checks. The original Spring Boot plain-text response is preserved with `PlainTextResponse`.

## Repository structure
```
app/__init__.py
app/main.py
buildspec.yml
Dockerfile
.dockerignore
.gitignore
requirements.txt
requirements-dev.txt
tests/test_main.py
ecs-task-definition.example.json
README.md
```

## Local test
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
pytest -q
uvicorn app.main:app --host 0.0.0.0 --port 8080
```
Visit `http://localhost:8080/demo/data` and `http://localhost:8080/actuator/health`.

## Docker test
```bash
docker build -t python-ecs-demo .
docker run -d --name python-ecs-demo -p 8080:8080 python-ecs-demo
docker logs python-ecs-demo
curl http://localhost:8080/demo/data
curl http://localhost:8080/actuator/health
```

## Push this folder to GitHub
Create an empty repository in GitHub, then from this folder:
```bash
git init
git add .
git commit -m "Convert Spring Boot ECS demo to Python FastAPI"
git branch -M main
git remote add origin https://github.com/YOUR_USER/YOUR_REPO.git
git push -u origin main
```
If replacing an existing GitHub repo, commit these files in a branch, review, then merge. Remove obsolete Java `src/`, `pom.xml`, and old Java-only Dockerfile from the deployment branch.

## AWS CodeBuild / CodePipeline / ECS deployment
The original buildspec uses ECR in `ap-southeast-2`, repository `ecr-springboot`, and ECS container name `spring-demo-ecr`. These are retained as defaults. CodeBuild discovers its AWS account dynamically, so verify it is the intended account (original example: `820381491374`).

1. In AWS ECR, ensure repository `ecr-springboot` exists in `ap-southeast-2` (or override `REPOSITORY_NAME` and `AWS_DEFAULT_REGION`).
2. Create a CodeBuild project with GitHub or CodePipeline as source, Linux managed image, **privileged mode enabled** for Docker builds, and the repository's `buildspec.yml`. Grant the CodeBuild role permissions for ECR authorization, layer uploads, image push, and required logs/artifact access.
3. Set `CONTAINER_NAME` in CodeBuild to exactly the container name in the ECS task definition. The default is `spring-demo-ecr`.
4. Create the CloudWatch Logs group `/ecs/python-ecs-demo`, or use your existing log group; ensure the ECS task execution role can pull from ECR and write logs.
5. Create or update an ECS Fargate task definition using `ecs-task-definition.example.json` as a **template**. Replace `ACCOUNT_ID`, the image tag, and the execution role ARN; adjust VPC/security-group and region details. Fargate requires `awsvpc` networking. The task exposes TCP 8080.
6. Create an ECS cluster and service (or update an existing service). Choose the task definition, subnets, security group, and desired task count. For public HTTP access, attach an Application Load Balancer with target type **IP**, listener 80/443, target port 8080, and health check path `/actuator/health`. Allow ALB-to-task traffic on TCP 8080. An ALB is optional; without it, use appropriate networking to reach the task.
7. In CodePipeline, configure GitHub source -> CodeBuild build -> Amazon ECS **standard deploy** action, targeting the cluster and service. The build emits `imagedefinitions.json`, which tells the deploy action which image to use. For a standalone CodeBuild-only workflow, the image is pushed but **the ECS service is not updated automatically**; update its task definition/service separately.
8. Push a commit. Confirm CodeBuild succeeds, image exists in ECR, pipeline deploy succeeds, ECS tasks become healthy, and `http://ALB_DNS/demo/data` responds. Check ECS stopped-task reasons and CloudWatch logs if tasks fail.

**Security/operations:** Do not put AWS access keys in GitHub. Use IAM roles and least privilege. Prefer HTTPS on the ALB. The sample has no authentication and is intended as a demo. The route returns the same plain-text response as the original Java controller.
