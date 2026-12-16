# Maharashtra Reference Walkthrough

Validates the end-to-end journey: **Maharashtra → Bus → District → Taluka → Village**.

1. **Select Maharashtra:** Displays all 36 Maharashtra districts (including Palghar LGD 675), मराठी/English labels, and district boundaries.
2. **Filter by Bus:** Surfaces MSRTC bus terminals (Swargate, Shivajinagar, Satara CBS, Ratnagiri, Ganeshpeth Nagpur), taluka stands (Wai, Shirur, Chiplun, Mahabaleshwar), and documented village stops.
3. **Inspect Operator Statistics:** Navigating to **Transport Operators → MSRTC** shows Economic Survey of Maharashtra 2023-24 figures (15,398 buses, 54.80 Lakh daily passengers) strictly at `geographic_level = state`.
4. **Select a Service:** Selecting *Pune (Shivajinagar) – Shirur MSRTC Ordinary* highlights the `estimated_road` dashed path and 5 ordered stops, with Outbound/Inbound direction switching.
5. **Open a Village Profile:**
   - **Ranjangaon Ganpati (LGD 556201, Shirur Taluka, Pune):** Shows verified boarding stop, outbound & inbound times, and verified same-day return.
   - **Panchgani (LGD 563201, Wai Taluka, Satara):** Shows outbound timetable only and explicitly reports *"Same-day return cannot be verified because timetable information is unavailable."*
6. **Inspect an Incomplete District:** Opening **Gadchiroli** shows *Confirmed service gap* (Kasansur) separated from *Data unavailable* (Gatta), with clickable counts and CSV export.
