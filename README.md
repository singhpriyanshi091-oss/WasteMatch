# WasteMatch

A digital industrial waste exchange platform. Companies list surplus materials (offers) or materials they need, and a matching engine ranks the best partners.

Technology & Sustainability Mini-Project, Bennett University. Supports SDG 12 (Responsible Consumption and Production).

## 1. Planning and Problem Identification
Industries discard usable surplus (metal offcuts, plastic regrind, cardboard, textile scrap) while other industries buy the same materials new. Finding a buyer is manual and slow, and an industry interview showed that quality and quantity consistency decide whether an exchange is practical. Our planning, team roles and idea selection are in the Milestone 1 proposal: `docs/Milestone1_Proposal.pdf`.

## 2. Design
Three-layer design: browser pages, Flask application, SQLite database, with the matching logic isolated in `matcher.py`. Architecture, workflow, data flow diagram, database design and UI wireframes are in `docs/WasteMatch_Design_Pack.pdf`.

## 3. Development and Implementation
- Browse, search and filter listings
- Add offers and needs with input validation
- Matching engine with ranked results and a per-criterion score breakdown
- JSON API: `/api/match/<id>`
- Stack: Python 3, Flask, SQLite, HTML, CSS, Jinja2, Git and GitHub

Matching score = 0.30 category + 0.20 text similarity (cosine) + 0.20 quantity fit + 0.15 quality grade + 0.15 proximity (Haversine), scaled to 0-100. Matches below 55 are hidden. See `matcher.py`.

## 4. Testing
| Test | Expected | Result |
|---|---|---|
| Open listings page | Table with 8 sample listings | Pass |
| Search "steel" | Only steel listings shown | Pass |
| Find matches for SteelCraft Industries | Rathi Foundry ranked first | Pass |
| Add a valid listing | Redirects to its match page | Pass |
| Add a listing with quantity -5 | Rejected with an error message | Pass |
| Open `/api/match/1` | JSON with ranked matches | Pass |

## 5. Results
For the steel offcut offer from SteelCraft Industries (Faridabad), the top match was the steel need from Rathi Foundry (Ghaziabad) with a score of 82.4. Listings from unrelated categories scored below 55 and were hidden. Evidence: `docs/WasteMatch_Research_Abstract.pdf` and the progress video linked below.

## 6. Conclusion
Weighted multi-criteria scoring finds realistic partners instantly and shows users why each partner was suggested.

## 7. Future Work
User accounts, material quality verification, transport cost estimation and a deal tracking module.

## Run locally
```
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000. The database is created with sample data on first run.

## Repository structure
- `app.py`: Flask routes and database
- `matcher.py`: matching engine
- `templates/`: HTML pages
- `docs/`: proposal, design pack, research abstract

## Progress video
PASTE_VIDEO_LINK_HERE

## Team
Priyanshi Singh (Team Leader), Krish Singh, Harshit Saini, Sarthak Rana, Deepanshu Kumar, Ravi Garhwal
