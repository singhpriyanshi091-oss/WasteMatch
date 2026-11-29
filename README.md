# WasteMatch

A digital industrial waste exchange platform. Companies list surplus materials (offers) or materials they need, and a matching engine ranks the best partners.

Technology & Sustainability Mini-Project, Bennett University. Supports SDG 12 (Responsible Consumption and Production).

## Features
- Browse, search and filter listings
- Add offers and needs with validation
- Ranked matches with a score breakdown
- JSON API: /api/match/<id>

## Matching score
0.30 category + 0.20 text similarity + 0.20 quantity fit + 0.15 quality + 0.15 proximity (scaled to 0-100, shown if 55 or higher). See matcher.py.

## Run locally
pip install -r requirements.txt
python app.py
Open http://127.0.0.1:5000. The database is created with sample data on first run.

## Files
- app.py: Flask routes and database
- matcher.py: matching engine
- templates/: HTML pages

## Team
Priyanshi Singh (Team Leader), Krish Singh, Harshit Saini, Sarthak Rana, Deepanshu Kumar, Ravi Garhwal
