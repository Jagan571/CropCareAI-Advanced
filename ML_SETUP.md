# Local ML setup
The ZIP does NOT contain a trained model or dataset. The app saves uploads without prediction until both models/leaf.keras and models/labels.json exist.

Use a labeled leaf image dataset you have permission to use. Arrange images in folders, one per disease or healthy class, e.g. dataset/Tomato_healthy/*.jpg and dataset/Tomato_Early_blight/*.jpg. Include enough representative images per class. Do not use the same image in both training and independent testing. The included validation split is for development only.

In your activated environment: pip install -r requirements-ml.txt
Then: python train_model.py --data "E:\\path\\to\\dataset" --epochs 10
Then restart: python manage.py runserver
Log in and visit /scan/ to upload a new leaf. The displayed score is a model score, not calibrated confidence. Existing scans are not automatically reprocessed. This basic classifier can be wrong, especially on unfamiliar crops or field photos; verify with an agricultural expert before treatment. No pesticide recommendations are generated. Test on held-out field images before relying on it. TensorFlow installation may require a compatible Python version and sufficient disk space.
