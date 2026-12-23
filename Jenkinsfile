
pipeline {
    agent any

    environment {
        GHCR_REGISTRY = 'ghcr.io'
        IMAGE_NAME = 'ashishpmca2024-max/helm1-flask'
        GIT_BRANCH = 'main'
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/python -m pip install --upgrade pip
                    .venv/bin/pip install -r requirements.txt
                '''
            }
        }

        stage('Unit Tests') {
            steps {
                sh '''
                    .venv/bin/python -m pytest tests/ -v
                '''
            }
        }

        stage('Build Docker Image') {
            steps {
                script {
                    def commit = sh(
                        script: 'git rev-parse --short=7 HEAD',
                        returnStdout: true
                    ).trim()

                    env.IMAGE_TAG = "${env.BUILD_NUMBER}-${commit}"
                }

                sh '''
                    docker build \
                      -t ${GHCR_REGISTRY}/${IMAGE_NAME}:${IMAGE_TAG} \
                      .
                '''
            }
        }

        stage('Push Image to GHCR') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'ghcr-creds',
                        usernameVariable: 'GHCR_USER',
                        passwordVariable: 'GHCR_TOKEN'
                    )
                ]) {
                    sh '''
                        set +x

                        echo "$GHCR_TOKEN" | docker login ghcr.io \
                          -u "$GHCR_USER" --password-stdin

                        docker push \
                          ${GHCR_REGISTRY}/${IMAGE_NAME}:${IMAGE_TAG}

                        docker logout ghcr.io
                    '''
                }
            }
        }

        stage('Update Helm Image Tag') {
            steps {
                sh '''
                    python3 scripts/update_image_tag.py \
                      "${IMAGE_TAG}"

                    git diff -- mychart/values.yaml
                '''
            }
        }

        stage('Push GitOps Changes') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'github-creds',
                        usernameVariable: 'GIT_USER',
                        passwordVariable: 'GIT_TOKEN'
                    )
                ]) {
                    sh '''
                        set +x

                        git config user.name "Jenkins CI"
                        git config user.email "jenkins@example.com"

                        git add mychart/values.yaml

                        if ! git diff --cached --quiet; then
                            git commit -m "Update Flask image to ${IMAGE_TAG}"
                        fi

                        cat > "$WORKSPACE/git-askpass.sh" <<'EOF'
#!/bin/sh
case "$1" in
    *Username*) printf '%s\\n' "$GIT_USER" ;;
    *Password*) printf '%s\\n' "$GIT_TOKEN" ;;
esac
EOF

                        chmod 700 "$WORKSPACE/git-askpass.sh"

                        trap 'rm -f "$WORKSPACE/git-askpass.sh"' EXIT

                        GIT_ASKPASS="$WORKSPACE/git-askpass.sh" \
                        GIT_TERMINAL_PROMPT=0 \
                        git push origin HEAD:main
                    '''
                }
            }
        }
    }

    post {
        success {
            echo 'CI successful. Argo CD will deploy the updated image.'
        }

        failure {
            echo 'CI failed. Check Jenkins console output.'
        }
    }
}
