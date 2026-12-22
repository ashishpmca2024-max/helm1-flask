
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
                    python3 -m pip install -r requirements.txt
                '''
            }
        }

        stage('Unit Tests') {
            steps {
                sh '''
                    python3 -m pytest tests/ -v
                '''
            }
        }

        stage('Build Docker Image') {
            steps {
                script {
                    env.IMAGE_TAG = "${BUILD_NUMBER}-${GIT_COMMIT.take(7)}"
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
                        echo "$GHCR_TOKEN" | docker login ghcr.io \
                          -u "$GHCR_USER" --password-stdin

                        docker push ${GHCR_REGISTRY}/${IMAGE_NAME}:${IMAGE_TAG}

                        docker logout ghcr.io
                    '''
                }
            }
        }

        stage('Update Helm Image Tag') {
            steps {
                sh '''
                    python3 scripts/update_image_tag.py \
                      ${IMAGE_TAG}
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
                        git config user.name "Jenkins CI"
                        git config user.email "jenkins@example.com"

                        git add mychart/values.yaml

                        git commit -m "Update Flask image to ${IMAGE_TAG}" || true

                        git push https://${GIT_USER}:${GIT_TOKEN}@github.com/YOUR_GITHUB_USERNAME/YOUR_REPOSITORY.git HEAD:${GIT_BRANCH}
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
