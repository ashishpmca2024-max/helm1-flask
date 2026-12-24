
pipeline {
    agent any

    stages {

        stage('Application CI/CD') {
            when {
                beforeAgent true
                anyOf {
                    changeset "app.py"
                    changeset "Dockerfile"
                    changeset "requirements.txt"
                    changeset "Jenkinsfile"
                }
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
                        sh '''
                            docker build \
                              -t ghcr.io/ashishpmca2024-max/helm1-flask:$BUILD_NUMBER \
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
                                  ghcr.io/ashishpmca2024-max/helm1-flask:$BUILD_NUMBER

                                docker logout ghcr.io
                            '''
                        }
                    }
                }

                stage('Update Helm Image Tag') {
                    steps {
                        sh '''
                            python3 scripts/update_image_tag.py "$BUILD_NUMBER"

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
                                    git commit -m "Update Flask image to $BUILD_NUMBER"
                                fi

                                cat > git-askpass.sh <<'EOF'
#!/bin/sh
case "$1" in
    *Username*) printf '%s\\n' "$GIT_USER" ;;
    *Password*) printf '%s\\n' "$GIT_TOKEN" ;;
esac
EOF

                                chmod 700 git-askpass.sh

                                trap 'rm -f git-askpass.sh' EXIT

                                GIT_ASKPASS="$PWD/git-askpass.sh" \
                                GIT_TERMINAL_PROMPT=0 \
                                git push origin HEAD:main
                            '''
                        }
                    }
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
