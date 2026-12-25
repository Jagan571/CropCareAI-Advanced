# Local assistant setup

The assistant uses Qwen 2.5:3b for English generation and IndicTrans2
distilled 200M for local translation in both directions. No translation
service is contacted at runtime. Models are not bundled in this ZIP.

In your activated project environment:
1. Install the optional dependencies: `pip install -r requirements-translation.txt`
2. Accept access conditions on Hugging Face for both models:
   https://huggingface.co/ai4bharat/indictrans2-indic-en-dist-200M
   https://huggingface.co/ai4bharat/indictrans2-en-indic-dist-200M
3. Log in using `hf auth login` (or `huggingface-cli login` on older versions).
4. Run `python download_translation_models.py` with internet access.
5. Ensure `ollama list` includes qwen2.5:3b, then run `python manage.py runserver`.
   Ollama must be running. Restart Django after setup.

English does not require translation models. First requests load models into RAM;
translation and generation can take more than 10 seconds on CPU. Measure on
your machine. Script validation does not guarantee linguistic accuracy. Have a
fluent speaker review agricultural translations. If translation fails, the
assistant returns a localized unavailable notice; check the Django terminal.
The code uses Hugging Face model-provided code (trust_remote_code=True);
review model repositories before downloading. Models are loaded locally only.
