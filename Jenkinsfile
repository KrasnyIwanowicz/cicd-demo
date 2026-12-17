// Declarative Pipeline — ten sam przepis co w GitHub Actions, inna składnia.
pipeline {
    agent any

    options {
        timeout(time: 15, unit: 'MINUTES')
        timestamps()
        buildDiscarder(logRotator(numToKeepStr: '20'))
        disableConcurrentBuilds()
    }

    // Lokalny Jenkins nie dostanie webhooka z GitHuba, więc odpytuje repo.
    // H = "hash": Jenkins rozkłada zadania w czasie (składnia cron, temat 16).
    triggers {
        pollSCM('H/2 * * * *')
    }

    environment {
        VENV = "${WORKSPACE}/.venv"
    }

    stages {
        stage('Setup') {
            steps {
                sh 'python3 --version'
                sh 'make venv'
            }
        }

        stage('Quality') {
            parallel {
                stage('Lint') {
                    steps { sh 'make lint' }
                }
                stage('Test') {
                    steps { sh 'make test' }
                }
            }
        }

        stage('Package') {
            steps {
                sh 'make build'
                archiveArtifacts artifacts: 'dist/*.whl', fingerprint: true
            }
        }

        stage('Deploy (symulacja)') {
            // when { branch 'main' } działa tylko w Multibranch Pipeline;
            // w zwykłym zadaniu pipeline sprawdzamy zmienną GIT_BRANCH.
            when {
                beforeInput true
                expression { env.GIT_BRANCH?.endsWith('main') }
            }
            input {
                message 'Wdrożyć na "produkcję"?'
                ok 'Wdrażaj'
            }
            steps {
                sh '''
                    mkdir -p /tmp/prod
                    cp dist/*.whl /tmp/prod/
                    echo "Wdrożono build #${BUILD_NUMBER} ($(git rev-parse --short HEAD))"
                '''
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true, testResults: 'reports/junit.xml'
        }
        success { echo 'Pipeline zielony.' }
        failure { echo 'Pipeline czerwony: sprawdź etap oznaczony na czerwono w Stage View.' }
    }
}
