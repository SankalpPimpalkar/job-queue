import random
from faker import Faker
from src.db import Session, engine
from src.models import Job, JobCreate

fake = Faker()


def main():
    clients = [
        fake.bothify(text="USR-####-??", letters="ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        for _ in range(3)
    ]

    with Session(engine) as session:
        for client_id in clients:
            for _ in range(5):
                data = JobCreate(
                    client_id=client_id,
                    payload={
                        "type": random.choice(["email", "report", "export"]),
                        "to": fake.email(),
                    },
                )
                session.add(Job.model_validate(data))
        session.commit()
    print(f"Added 15 jobs for: {', '.join(clients)}")


if __name__ == "__main__":
    main()