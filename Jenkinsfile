pipeline {
    agent any

    environment {
        GITHUB_REPO      = 'Armin-Grobbelaar/MoreLikeJesus'
        COMPOSE_FILE     = 'docker-compose.yml'
        BACKEND_DIR      = 'backend'
        FRONTEND_DIR     = 'frontend'
        // Jenkins credential IDs (configure in Jenkins > Credentials)
        GITHUB_SSH_CRED  = 'github-ssh'
    }

    options {
        timeout(time: 45, unit: 'MINUTES')
        disableConcurrentBuilds()
        buildDiscarder(logRotator(numToKeepStr: '10'))
    }

    stages {
        stage('Checkout') {
            steps {
                echo '📥 Checking out source...'
                checkout scm
            }
        }

        // ─── Backend ───────────────────────────────────────────
        stage('Backend — Install') {
            steps {
                echo '🐍 Installing backend dependencies...'
                dir(BACKEND_DIR) {
                    sh '''
                        python3 -m venv .venv
                        . .venv/bin/activate
                        pip install -q --upgrade pip
                        pip install -q -r requirements.txt
                        pip install -q -r tests/requirements-test.txt
                    '''
                }
            }
        }

        stage('Backend — Tests') {
            steps {
                echo '🧪 Running backend tests...'
                dir(BACKEND_DIR) {
                    sh '''
                        . .venv/bin/activate
                        pytest tests/ -v --tb=short \
                            --junitxml=test-results/backend-junit.xml \
                            2>&1 | tee test-results/backend-output.txt
                    '''
                }
            }
            post {
                always {
                    junit allowEmptyResults: true,
                          testResults: 'backend/test-results/backend-junit.xml'
                    archiveArtifacts artifacts: 'backend/test-results/**',
                                     allowEmptyArchive: true
                }
            }
        }

        // ─── Frontend ──────────────────────────────────────────
        stage('Frontend — Install') {
            steps {
                echo '⚛️  Installing frontend dependencies...'
                dir(FRONTEND_DIR) {
                    sh 'npm ci --prefer-offline 2>&1 || npm install'
                }
            }
        }

        stage('Frontend — Tests') {
            steps {
                echo '🧪 Running frontend tests...'
                dir(FRONTEND_DIR) {
                    sh '''
                        mkdir -p test-results
                        npm test -- --watchAll=false --passWithNoTests \
                            --reporters=default \
                            2>&1 | tee test-results/frontend-output.txt
                    '''
                }
            }
            post {
                always {
                    archiveArtifacts artifacts: 'frontend/test-results/**',
                                     allowEmptyArchive: true
                }
            }
        }

        // ─── Build & Deploy (main branch only) ─────────────────
        stage('Frontend — Build') {
            when { branch 'main' }
            steps {
                echo '🔨 Building Next.js production bundle...'
                dir(FRONTEND_DIR) {
                    sh 'npm run build'
                }
            }
        }

        stage('Docker — Build Images') {
            when { branch 'main' }
            steps {
                echo '🐳 Building Docker images...'
                sh 'docker compose -f ${COMPOSE_FILE} build morelikejesus-backend morelikejesus-frontend'
            }
        }

        stage('Deploy') {
            when { branch 'main' }
            steps {
                echo '🚀 Deploying to local Docker...'
                sh '''
                    docker compose -f ${COMPOSE_FILE} up -d --no-deps \
                        morelikejesus-backend morelikejesus-frontend
                    echo "Waiting for backend to be ready..."
                    for i in $(seq 1 12); do
                        if curl -sf http://localhost:8100/health > /dev/null; then
                            echo "✅ Backend healthy"
                            break
                        fi
                        echo "  Attempt $i/12 — not ready yet..."
                        sleep 5
                    done
                    curl -f http://localhost:8100/health || exit 1
                '''
            }
        }

        stage('Push to GitHub') {
            when { branch 'main' }
            steps {
                echo '📤 Pushing to GitHub...'
                withCredentials([sshUserPrivateKey(
                    credentialsId: env.GITHUB_SSH_CRED,
                    keyFileVariable: 'SSH_KEY'
                )]) {
                    sh '''
                        export GIT_SSH_COMMAND="ssh -i $SSH_KEY -o StrictHostKeyChecking=no"
                        git config user.email "armin.grobbelaar256@gmail.com"
                        git config user.name "Armin Grobbelaar (Jenkins)"
                        git add -A
                        if ! git diff --staged --quiet; then
                            git commit -m "ci: automated build $(date -u +%Y-%m-%dT%H:%M:%SZ) [skip ci]"
                        fi
                        git push origin main
                    '''
                }
            }
        }
    }

    post {
        success {
            echo '✅ Pipeline completed successfully!'
        }
        failure {
            echo '❌ Pipeline failed — check the logs above'
        }
        always {
            cleanWs(cleanWhenAborted: true,
                    cleanWhenFailure: false,
                    cleanWhenSuccess: true)
        }
    }
}
