# Build the image
docker build -t hashveno-ai .

# Run the container
docker run -d -p 8888:8888 --gpus all --name ai-server hashveno-ai