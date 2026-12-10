import argparse
import os

from redis import Redis
from rq import Queue

from tasks import render_tile


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--nx", type=int, default=6)
    parser.add_argument("--ny", type=int, default=4)
    parser.add_argument("--tile-size", type=int, default=512)
    parser.add_argument("--max-iter", type=int, default=2000)
    args = parser.parse_args()

    redis = Redis.from_url(
        os.getenv("REDIS_URL", "redis://redis:6379")
    )
    queue = Queue("default", connection=redis)

    # Domain in the complex plane
    xmin, xmax = -2.0, 1.0
    ymin, ymax = -1.0, 1.0

    width = args.nx * args.tile_size
    height = args.ny * args.tile_size

    dx = (xmax - xmin) / width
    dy = (ymax - ymin) / height

    for iy in range(args.ny):
        for ix in range(args.nx):
            job = queue.enqueue(
                render_tile,
                kwargs={
                    "x0": xmin + ix*args.tile_size*dx,
                    "y0": ymin + iy*args.tile_size*dy,
                    "dx": dx,
                    "dy": dy,
                    "width": args.tile_size,
                    "height": args.tile_size,
                    "max_iter": args.max_iter,
                },
                job_timeout=1800,
                result_ttl=86400,
                meta={
                    "tile_x": ix,
                    "tile_y": iy,
                    "nx": args.nx,
                    "ny": args.ny,
                },
                description=f"Render tile ({ix}, {iy})",
            )

            print(f"Submitted ({ix}, {iy}): {job.id}",
                  flush=True)

    print(f"Submitted {args.nx * args.ny} jobs.")
    print(f"Current queue length: {len(queue)}")


if __name__ == "__main__":
    main()
