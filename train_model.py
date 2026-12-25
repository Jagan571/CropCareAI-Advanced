"""Train on a labeled image folder: dataset/class_name/image.jpg."""
import argparse
import json
from pathlib import Path
import tensorflow as tf

parser = argparse.ArgumentParser()
parser.add_argument("--data", required=True)
parser.add_argument("--epochs", type=int, default=10)
args = parser.parse_args()
tf.keras.utils.set_random_seed(42)
common = dict(directory=args.data, validation_split=0.2, seed=42,
              image_size=(224, 224), batch_size=32)
train = tf.keras.utils.image_dataset_from_directory(subset="training", **common)
valid = tf.keras.utils.image_dataset_from_directory(subset="validation", **common)
labels = train.class_names
if len(labels) < 2:
    raise ValueError("At least two class folders are required.")
model = tf.keras.Sequential([
    tf.keras.layers.Input(shape=(224, 224, 3)),
    tf.keras.layers.Rescaling(1./255),
    tf.keras.layers.Conv2D(32, 3, activation="relu"),
    tf.keras.layers.MaxPooling2D(),
    tf.keras.layers.Conv2D(64, 3, activation="relu"),
    tf.keras.layers.MaxPooling2D(),
    tf.keras.layers.Conv2D(128, 3, activation="relu"),
    tf.keras.layers.GlobalAveragePooling2D(),
    tf.keras.layers.Dense(len(labels), activation="softmax"),
])
model.compile(optimizer="adam", loss="sparse_categorical_crossentropy", metrics=["accuracy"])
model.fit(train, validation_data=valid, epochs=args.epochs)
out = Path(__file__).resolve().parent / "models"
out.mkdir(exist_ok=True)
model.save(out / "leaf.keras")
(out / "labels.json").write_text(json.dumps(labels), encoding="utf-8")
print("Saved model and labels to", out)
