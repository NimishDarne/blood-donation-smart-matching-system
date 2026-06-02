# User Guide

## Home

The home page summarizes donors, current availability, created requests, and fulfilled requests.

## Donor Management

Use **Register donor** to record contact details, blood group, location, availability, and donation history. Coordinates are required because matching uses geodesic distance. The table below the form shows registered donors.

## Blood Requests

Create a request with the patient's required blood group, hospital coordinates, urgency, and requested units. Use request status updates to mark progress as `open`, `matched`, `fulfilled`, or `cancelled`.

## Smart Matching

Select a request and click **Find best donors**. Only compatible, available, donation-eligible donors are listed. The score breakdown makes the ordering transparent.

## Analytics

Review blood-group distribution, top cities, and monthly donation trends. Sample history is created during sample loading.

## ML Predictions

Use this after training the model. Enter a donor's features and click **Predict response**. The page shows a probability and the strongest SHAP factors. The prediction estimates response behavior only; it does not determine transfusion eligibility.

## Operational Safety

Always follow local blood-bank procedures. Confirm identity, perform required screening and crossmatching, and use clinician judgment before transfusion.
