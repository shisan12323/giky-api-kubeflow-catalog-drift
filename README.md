# Review saved Giky rate changes in Kubeflow Pipelines

This lightweight Kubeflow Pipelines component compares two saved [Giky API](https://gikyapi.com/) media model catalogs at the exact operation, resolution, duration, billing unit and conditions. Teams can use it before updating media workflow estimates when a refreshed catalog changes pricing. The component calculates with decimal strings and distinguishes newly available rate rows, removed rows, base-rate changes and changes to input-image fee rules.

Pass two JSON objects shaped like the documented catalog response. No key or hosted cluster is needed for the fixture. On Python 3.10 or later, create a virtual environment and run:

    python -m pip install -r requirements.txt
    python verify.py

The runner verifies an added 1080p rate, a removed 480p rate, a 720p no-audio rate change and a separate image fee change. It also verifies that two representations of an unchanged audio rate compare equal and rejects an ambiguous duplicate. The verifier compiles a reusable pipeline IR, then runs the component through KFP's native subprocess runner with synthetic input.

The component reads both snapshots from the pipeline inputs. It makes no network requests and never starts a job or invokes a model. See [Giky API docs](https://gikyapi.com/docs/) for the current public catalog endpoint and the pricing terms for real media generation.
