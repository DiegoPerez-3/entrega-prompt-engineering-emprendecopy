# EmprendeCopy

A Streamlit app that drafts Spanish marketing copy for a product or service. The form collects the audience, channel and tone. The result includes a title, description, keywords and hashtags for review.

## Handling incomplete output

I use a structured response from Groq and validate the fields with [a Pydantic model](generar.py). For example, the model adds a missing `#` to a hashtag and rejects a list made up entirely of blank entries.

The [seven validation tests](tests/test_modelos.py) exercise the model with local data. They do not measure the quality of generated copy.

## Run locally

Use Python 3.10 or later in a virtual environment. Copy [.env.example](.env.example) to `.env` and set `GROQ_API_KEY` to enable generation.

```sh
python -m pip install -r requirements.txt
python -m pytest tests/test_modelos.py
python -m streamlit run app.py
```
