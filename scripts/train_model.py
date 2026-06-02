"""Train candidate response models and save the selected model."""

from app.ml.train import train_and_save


if __name__ == "__main__":
    summary = train_and_save()
    print("Training complete")
    print(summary)
