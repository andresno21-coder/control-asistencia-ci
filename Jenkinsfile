// Flujo de integracion continua del proyecto Control de asistencia.
// Jenkins revisa el repositorio cada dos minutos y, si hay un cambio,
// construye las imagenes, ejecuta las pruebas, levanta los dos contenedores
// y ejecuta la operacion de ejemplo (marcar entrada y salida).
pipeline {
    agent any

    triggers {
        pollSCM('H/2 * * * *')
    }

    options {
        disableConcurrentBuilds()
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }

    stages {
        stage('Descarga del codigo') {
            steps {
                sh 'git log -1 --format="Commit %h de %an: %s"'
            }
        }
        stage('Construccion') {
            steps {
                sh 'docker compose build'
            }
        }
        stage('Pruebas') {
            steps {
                sh 'docker compose run --rm --no-deps web python -m pytest -q'
            }
        }
        stage('Puesta en marcha') {
            steps {
                sh 'docker compose up -d'
                sh 'sh ci/verificar.sh'
            }
        }
    }

    post {
        failure {
            sh 'docker compose logs --tail 30 || true'
        }
    }
}
