# Preface

This is an educational project for my students of 2027 fall semester (masters
of applied math). It shows the basic idea of having a task queue scaffolded
around Python Redis and intended as a toy demonstration, capable to be scaled
on a larger k8s cluster.

Scripts were drafted in a rush and can contain mistakes.

# Note

Get minikube (unless already installed):

    $ curl -LO https://github.com/kubernetes/minikube/releases/latest/download/minikube-linux-amd64
    $ sudo install minikube-linux-amd64 /usr/local/bin/minikube

Setup the cluster:

    $ minikube start --driver=docker --cpus=4 --memory=4096

Inspect:

    $ minikube kubectl get nodes
    $ minikube kubectl get pods -A

That's a bit tedious to repeat `minikube kubectl` every time. We might want to
shorten this command to just `minikube`. Shell allows us to define such aliases:

    $ alias kubectl="minikube kubectl --"

Build the image as usual and import it into Minikube (worker and queue can
share same image):

    $ docker build -t rq-demo:v1 .
    $ minikube image load rq-demo:v1

This avoids setting up a Docker registry and works independently of the
cluster's choice of container runtime.

Deploy the app:

    $ kubectl apply -f k8s/redis.yaml
    $ kubectl rollout status deployment/redis

    $ kubectl apply -f k8s/worker.yaml
    $ kubectl apply -f k8s/producer.yaml

Observe the pods:

    $ kubectl get pods -w

Observe the worker's logs:

    $ kubectl logs -l app=worker -f --prefix

Inspect the Redis queue:

    $ kubectl exec deployment/redis -- redis-cli LLEN rq:queue:default

or continuously:

    $ watch -n 1 'minikube kubectl -- exec deployment/redis -- redis-cli LLEN rq:queue:default'

For repeated submission, delete and recreate the producer Job:

    $ kubectl delete job producer
    $ kubectl apply -f k8s/producer.yaml


| Experiment	                | Command                                       |
| ----------------------------- | --------------------------------------------- |
| Stop all consumers            | kubectl scale deployment worker --replicas=0  |
| Start one consumer            | kubectl scale deployment worker --replicas=1  |
| Scale horizontally            | kubectl scale deployment worker --replicas=3  |
| Oversubscribe CPU resources   | kubectl scale deployment worker --replicas=8  |
| Destroy an individual Pod	    | kubectl delete pod <name>                     |
| Inspect scheduling decisions  | kubectl describe pod <name>                   |
| Restart the entire Deployment | kubectl rollout restart deployment/worker     |

Additionally, refer to minikube's dashboard:

    $ minikube dashboard

Resource consumption metrics:

    $ minikube addons enable metrics-server
    $ kubectl top nodes
    $ kubectl top pods

You can inspect the queue and worker state using the RQ CLI from any worker
container:

    kubectl exec deployment/worker -- \
        rq info --url redis://redis:6379

An individual completed job can be inspected programmatically:

    from redis import Redis
    from rq.job import Job

    redis = Redis.from_url("redis://redis:6379")

    job = Job.fetch(job_id, connection=redis)

    print(job.get_status())
    print(job.meta)

    result = job.return_value()

    if result is not None:
        print(result["hostname"])
        print(result["elapsed"])

        with open("tile.png", "wb") as f:
            f.write(result["png"])
