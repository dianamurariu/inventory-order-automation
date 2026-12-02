pipeline{
    agent any

    envirnonment {
        VENV_DIR =".venv"
        PYTHON = "${VENV_DIR}/bin/python"
        PYTEST = "${VENV_DIR}/bin/pytest"
        PYTHONPATH = "."
    }

    stages {
        stage('Setup Environment') {
            steps {
                sh '''
                python3 -m venv ${VENV_DIR}
                ${PYTHON} - m pip install --upgrade pip ${PYTHON} -m pip install -r requirements.txt
                '''
            }
        }
        stage('Smoke Tests') {
            steps {
                sh '${PYTEST} -v -m smoke --junitxml=reports/smoke-junit.xml'
            }
        }
        stage('Full Test Suite & Reports') {
            steps {
                sh '''
                mkdir -p reports
                ${PYTEST} -v \
                --html=reports/report.html \
                --self-contained-html \
                --junitxml=reports/junit.xml
                '''
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true, testResults: 'reports/*.xml'
            archiveArtifacts artifacts: 'reports/*', allowEmptyResults: true
        }
        success {
            echo 'All automated tests passed and reports were archived.'
        }
        failure {
            echo 'Test suites failed. Check JUnit and HTML reports in artifacts.'
        }
    }
}