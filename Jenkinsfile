pipeline {
    agent any
    
    environment {
        // Change this to your actual GitHub username
        PATH = "/opt/homebrew/bin:/usr/local/bin:${env.PATH}"
        GITHUB_USER = 'dhanraj6377'
        IMAGE_NAME = "ghcr.io/${GITHUB_USER}/devops-flask-app:latest"
    }
    
    stages {
        stage('Checkout') {
            steps {
                // This pulls the code from your GitHub repo
                checkout scm
            }
        }
        
        stage('Build Docker Image') {
            steps {
                dir('app') {
                    sh "docker build -t ${IMAGE_NAME} ."
                }
            }
        }
        
        stage('Push to GitHub Registry') {
            steps {
                // Using the exact credential ID you provided
                withCredentials([usernamePassword(credentialsId: 'dockerhub-credentials', passwordVariable: 'GIT_PAT', usernameVariable: 'GIT_USER')]) {
                    // Login to GitHub Container Registry (ghcr.io)
                    sh 'echo $GIT_PAT | docker login ghcr.io -u $GIT_USER --password-stdin'
                    // Push the image
                    sh "docker push ${IMAGE_NAME}"
                }
            }
        }
        
        stage('Deploy to Kubernetes') {
            steps {
                dir('k8s') {
                    sh 'kubectl apply -f redis.yaml'
                    sh 'kubectl apply -f app.yaml'
                    sh 'kubectl rollout status deployment/flask-app --timeout=60s'
                }
            }
        }
    }
}