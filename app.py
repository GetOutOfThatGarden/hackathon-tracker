import streamlit as st
import json
import os
from datetime import datetime, timedelta
import requests
from bs4 import BeautifulSoup
import pandas as pd

# Page config
st.set_page_config(
    page_title="🏆 Hackathon Tracker",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Simple password protection
PASSWORD = "superteam2026"  # Change this to your preferred password

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.title("🔒 Hackathon Tracker")
    st.markdown("Please enter the password to access this dashboard.")
    password_input = st.text_input("Password", type="password")
    if st.button("Login"):
        if password_input == PASSWORD:
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("Incorrect password")
    st.stop()

# Data file path
DATA_FILE = "data/hackathons.json"

def load_hackathons():
    """Load hackathons from JSON file"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    return []

def save_hackathons(hackathons):
    """Save hackathons to JSON file"""
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, 'w') as f:
        json.dump(hackathons, f, indent=2)

def init_data():
    """Initialize with default hackathons if file doesn't exist"""
    if not os.path.exists(DATA_FILE):
        default_hackathons = [
            {
                "id": 1,
                "name": "Solana Privacy Hackathon",
                "date": "2026-02-28",
                "deadline": "2026-02-20",
                "status": "Results Out",
                "result": "Pending",
                "prize_pool": "$50,000",
                "project_name": "",
                "notes": "Privacy-focused dApps on Solana",
                "url": "https://solana.com/hackathon/privacy",
                "created_at": datetime.now().isoformat()
            },
            {
                "id": 2,
                "name": "Colosseum Agent Hackathon",
                "date": "2026-02-25",
                "deadline": "2026-02-20",
                "status": "Submitted",
                "result": "",
                "prize_pool": "$30,000",
                "project_name": "MinKYC",
                "notes": "Agent-based KYC solution using AI",
                "url": "https://colosseum.org/hackathon",
                "created_at": datetime.now().isoformat()
            },
            {
                "id": 3,
                "name": "Solana Mobile Hackathon",
                "date": "2026-03-09",
                "deadline": "2026-03-09",
                "status": "Not Started",
                "result": "",
                "prize_pool": "$100,000",
                "project_name": "",
                "notes": "Mobile-first Solana apps. 20 days left!",
                "url": "https://solana.com/hackathon/mobile",
                "created_at": datetime.now().isoformat()
            },
            {
                "id": 4,
                "name": "Superteam Earn Open Innovation Track",
                "date": "2026-03-31",
                "deadline": "2026-03-25",
                "status": "Not Started",
                "result": "",
                "prize_pool": "$25,000",
                "project_name": "",
                "notes": "Open innovation projects on Solana ecosystem",
                "url": "https://earn.superteam.fun",
                "created_at": datetime.now().isoformat()
            }
        ]
        save_hackathons(default_hackathons)

def get_status_emoji(status):
    """Get emoji for status"""
    status_emojis = {
        "Not Started": "⭕",
        "In Progress": "🔥",
        "Submitted": "📤",
        "Judging": "⚖️",
        "Results Out": "📢",
        "Won": "🏆",
        "Lost": "💔"
    }
    return status_emojis.get(status, "❓")

def get_result_emoji(result):
    """Get emoji for result"""
    if result == "Won":
        return "🎉"
    elif result == "Lost":
        return "😔"
    elif result == "Pending":
        return "⏳"
    return ""

def calculate_countdown(deadline_str):
    """Calculate days until deadline"""
    try:
        deadline = datetime.strptime(deadline_str, "%Y-%m-%d")
        now = datetime.now()
        diff = deadline - now
        days = diff.days
        if days < 0:
            return "🔴 Overdue", "red"
        elif days == 0:
            return "⚠️ Due Today!", "orange"
        elif days <= 3:
            return f"⏰ {days} days left", "orange"
        elif days <= 7:
            return f"📅 {days} days left", "yellow"
        else:
            return f"✅ {days} days left", "green"
    except:
        return "❓ Unknown", "gray"

def scrape_devpost_hackathons():
    """Scrape upcoming hackathons from DevPost"""
    try:
        url = "https://devpost.com/hackathons"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        hackathons = []
        
        # Try multiple selectors for robustness
        selectors = [
            '.hackathon-tile',
            '[data-testid="hackathon-tile"]',
            '.challenge-tile',
            '.upcoming-challenge'
        ]
        
        for selector in selectors:
            tiles = soup.select(selector)
            if tiles:
                break
        
        # If no specific tiles found, look for common patterns
        if not tiles:
            tiles = soup.find_all('a', href=lambda x: x and '/hackathons/' in x)
        
        for tile in tiles[:10]:  # Limit to 10 results
            try:
                # Try different selectors for title
                title_elem = tile.select_one('.title') or tile.select_one('h2') or tile.select_one('h3') or tile.select_one('.challenge-title')
                title = title_elem.text.strip() if title_elem else "Unknown Hackathon"
                
                # Get URL
                href = tile.get('href', '')
                if href and not href.startswith('http'):
                    href = f"https://devpost.com{href}"
                
                # Get dates
                date_elem = tile.select_one('.date') or tile.select_one('.submission-period') or tile.select_one('.time-remaining')
                dates = date_elem.text.strip() if date_elem else "Dates TBA"
                
                # Get prize info
                prize_elem = tile.select_one('.prize') or tile.select_one('[data-testid="prize-amount"]')
                prize = prize_elem.text.strip() if prize_elem else "Prizes TBA"
                
                hackathons.append({
                    'title': title,
                    'url': href,
                    'dates': dates,
                    'prize': prize
                })
            except Exception as e:
                continue
        
        return hackathons
    except Exception as e:
        st.error(f"Error scraping DevPost: {str(e)}")
        return []

def get_mock_devpost_hackathons():
    """Return mock data when scraping fails"""
    return [
        {"title": "ETHGlobal Online 2026", "dates": "Mar 1-15, 2026", "prize": "$250,000", "url": "https://ethglobal.com/events/online"},
        {"title": "AI Sustainability Hackathon", "dates": "Feb 20 - Mar 5, 2026", "prize": "$50,000", "url": "https://devpost.com"},
        {"title": "Web3 Gaming Hackathon", "dates": "Mar 10-24, 2026", "prize": "$100,000", "url": "https://devpost.com"},
        {"title": "Climate Tech Challenge", "dates": "Mar 15-30, 2026", "prize": "$75,000", "url": "https://devpost.com"},
        {"title": "Healthcare AI Hackathon", "dates": "Apr 1-15, 2026", "prize": "$125,000", "url": "https://devpost.com"},
    ]

# Initialize data
init_data()

# Dark mode toggle in sidebar
st.sidebar.title("⚙️ Settings")
dark_mode = st.sidebar.checkbox("🌙 Dark Mode", value=True)

# Custom CSS
if dark_mode:
    st.markdown("""
    <style>
    .stApp {
        background-color: #1a1a2e;
        color: #eaeaea;
    }
    .css-1d391kg {
        background-color: #16213e;
    }
    .stButton>button {
        background-color: #e94560;
        color: white;
        border-radius: 10px;
        border: none;
        padding: 10px 24px;
    }
    .stTextInput>div>div>input, .stTextArea>div>div>textarea {
        background-color: #0f3460;
        color: white;
        border: 1px solid #e94560;
    }
    .stSelectbox>div>div>div {
        background-color: #0f3460;
        color: white;
    }
    </style>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
    <style>
    .stApp {
        background-color: #f8f9fa;
        color: #212529;
    }
    .stButton>button {
        background-color: #0d6efd;
        color: white;
        border-radius: 10px;
        border: none;
        padding: 10px 24px;
    }
    </style>
    """, unsafe_allow_html=True)

# Main title
st.title("🏆 Niall's Hackathon Tracker")
st.markdown("*Track your hackathon journey from submission to victory!* 🚀")

# Navigation
tab1, tab2, tab3, tab4 = st.tabs(["📊 Dashboard", "➕ Add Hackathon", "🔍 Discover", "📅 Timeline"])

hackathons = load_hackathons()

# Tab 1: Dashboard
with tab1:
    st.header("📊 My Hackathons")
    
    if not hackathons:
        st.info("No hackathons yet! Add one in the 'Add Hackathon' tab.")
    else:
        # Stats row
        col1, col2, col3, col4 = st.columns(4)
        
        total = len(hackathons)
        submitted = len([h for h in hackathons if h['status'] == 'Submitted'])
        results_out = len([h for h in hackathons if h['status'] == 'Results Out'])
        won = len([h for h in hackathons if h['result'] == 'Won'])
        
        with col1:
            st.metric("🎯 Total Entered", total)
        with col2:
            st.metric("📤 Submitted", submitted)
        with col3:
            st.metric("📢 Results Out", results_out)
        with col4:
            st.metric("🏆 Wins", won)
        
        st.divider()
        
        # Display hackathons as cards
        for hackathon in sorted(hackathons, key=lambda x: x['deadline']):
            with st.container():
                countdown, color = calculate_countdown(hackathon['deadline'])
                
                col1, col2, col3 = st.columns([2, 2, 1])
                
                with col1:
                    st.subheader(f"{get_status_emoji(hackathon['status'])} {hackathon['name']}")
                    if hackathon['project_name']:
                        st.markdown(f"**Project:** {hackathon['project_name']}")
                    st.markdown(f"💰 **Prize Pool:** {hackathon['prize_pool']}")
                
                with col2:
                    st.markdown(f"**Deadline:** {hackathon['deadline']}")
                    st.markdown(f"**{countdown}**")
                    st.markdown(f"Status: `{hackathon['status']}`")
                    if hackathon['result']:
                        st.markdown(f"Result: **{hackathon['result']}** {get_result_emoji(hackathon['result'])}")
                
                with col3:
                    if st.button("✏️ Edit", key=f"edit_{hackathon['id']}"):
                        st.session_state['edit_id'] = hackathon['id']
                        st.rerun()
                    if st.button("🗑️ Delete", key=f"delete_{hackathon['id']}"):
                        hackathons = [h for h in hackathons if h['id'] != hackathon['id']]
                        save_hackathons(hackathons)
                        st.success("Deleted!")
                        st.rerun()
                
                if hackathon['notes']:
                    with st.expander("📝 Notes"):
                        st.markdown(hackathon['notes'])
                        if hackathon['url']:
                            st.markdown(f"🔗 [Hackathon Link]({hackathon['url']})")
                
                st.divider()

# Tab 2: Add/Edit Hackathon
with tab2:
    # Check if editing
    edit_mode = 'edit_id' in st.session_state
    edit_hackathon = None
    
    if edit_mode:
        edit_hackathon = next((h for h in hackathons if h['id'] == st.session_state['edit_id']), None)
    
    if edit_mode and edit_hackathon:
        st.header(f"✏️ Edit: {edit_hackathon['name']}")
    else:
        st.header("➕ Add New Hackathon")
    
    with st.form("hackathon_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Hackathon Name", value=edit_hackathon['name'] if edit_hackathon else "")
            deadline = st.date_input("Submission Deadline", 
                value=datetime.strptime(edit_hackathon['deadline'], "%Y-%m-%d") if edit_hackathon else datetime.now())
            prize_pool = st.text_input("Prize Pool", value=edit_hackathon['prize_pool'] if edit_hackathon else "")
            project_name = st.text_input("Project Name", value=edit_hackathon['project_name'] if edit_hackathon else "")
        
        with col2:
            status = st.selectbox("Status", 
                ["Not Started", "In Progress", "Submitted", "Judging", "Results Out", "Won", "Lost"],
                index=["Not Started", "In Progress", "Submitted", "Judging", "Results Out", "Won", "Lost"].index(edit_hackathon['status']) if edit_hackathon else 0)
            result = st.selectbox("Result", 
                ["", "Pending", "Won", "Lost"],
                index=["", "Pending", "Won", "Lost"].index(edit_hackathon['result']) if edit_hackathon else 0)
            url = st.text_input("Hackathon URL", value=edit_hackathon['url'] if edit_hackathon else "")
        
        notes = st.text_area("Notes (Project links, repos, etc.)", 
            value=edit_hackathon['notes'] if edit_hackathon else "")
        
        submitted_btn = st.form_submit_button("💾 Save Hackathon")
        
        if submitted_btn:
            if not name:
                st.error("Please enter a hackathon name!")
            else:
                if edit_mode and edit_hackathon:
                    # Update existing
                    edit_hackathon['name'] = name
                    edit_hackathon['deadline'] = deadline.strftime("%Y-%m-%d")
                    edit_hackathon['status'] = status
                    edit_hackathon['result'] = result
                    edit_hackathon['prize_pool'] = prize_pool
                    edit_hackathon['project_name'] = project_name
                    edit_hackathon['notes'] = notes
                    edit_hackathon['url'] = url
                    del st.session_state['edit_id']
                else:
                    # Add new
                    new_id = max([h['id'] for h in hackathons], default=0) + 1
                    new_hackathon = {
                        "id": new_id,
                        "name": name,
                        "date": deadline.strftime("%Y-%m-%d"),
                        "deadline": deadline.strftime("%Y-%m-%d"),
                        "status": status,
                        "result": result,
                        "prize_pool": prize_pool or "TBA",
                        "project_name": project_name,
                        "notes": notes,
                        "url": url,
                        "created_at": datetime.now().isoformat()
                    }
                    hackathons.append(new_hackathon)
                
                save_hackathons(hackathons)
                st.success("✅ Hackathon saved successfully!")
                st.balloons()

# Tab 3: Discover (DevPost Scraper)
with tab3:
    st.header("🔍 Discover Upcoming Hackathons")
    st.markdown("Find hackathons from DevPost and other sources")
    
    col1, col2 = st.columns([1, 3])
    with col1:
        if st.button("🔄 Refresh Data"):
            with st.spinner("Scraping DevPost..."):
                scraped = scrape_devpost_hackathons()
                if not scraped:
                    scraped = get_mock_devpost_hackathons()
                    st.info("Using sample data (scraping may be blocked)")
                st.session_state['scraped_hackathons'] = scraped
    
    if 'scraped_hackathons' in st.session_state:
        for h in st.session_state['scraped_hackathons']:
            with st.container():
                st.subheader(h['title'])
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.markdown(f"📅 {h['dates']}")
                with col2:
                    st.markdown(f"💰 {h['prize']}")
                with col3:
                    st.markdown(f"🔗 [View on DevPost]({h['url']})")
                st.divider()
    else:
        st.info("Click 'Refresh Data' to load upcoming hackathons!")
        
        # Show some popular hackathon platforms
        st.subheader("Popular Platforms")
        platforms = [
            ("🌐 DevPost", "https://devpost.com/hackathons", "Largest hackathon community"),
            ("⧗ ETHGlobal", "https://ethglobal.com/events", "Ethereum hackathons"),
            ("🔗 Chainlink Hackathons", "https://chain.link/hackathon", "Web3 and oracle hackathons"),
            ("☀️ Solana Foundation", "https://solana.com/hackathons", "Solana ecosystem"),
            ("🤗 Hugging Face", "https://huggingface.co/hackathons", "AI/ML hackathons"),
        ]
        
        for emoji_name, url, desc in platforms:
            st.markdown(f"**{emoji_name}** - [{desc}]({url})")

# Tab 4: Timeline/Calendar
with tab4:
    st.header("📅 Timeline View")
    
    if hackathons:
        # Create timeline data
        df_data = []
        for h in hackathons:
            df_data.append({
                'Hackathon': h['name'],
                'Deadline': h['deadline'],
                'Status': h['status'],
                'Prize': h['prize_pool'],
                'Project': h['project_name'] or 'N/A'
            })
        
        df = pd.DataFrame(df_data)
        df['Deadline'] = pd.to_datetime(df['Deadline'])
        df = df.sort_values('Deadline')
        
        st.dataframe(df, use_container_width=True)
        
        # Simple timeline visualization
        st.subheader("⏱️ Upcoming Deadlines")
        
        now = datetime.now()
        upcoming = [h for h in hackathons if datetime.strptime(h['deadline'], "%Y-%m-%d") >= now]
        upcoming = sorted(upcoming, key=lambda x: x['deadline'])
        
        for i, h in enumerate(upcoming[:5]):
            deadline = datetime.strptime(h['deadline'], "%Y-%m-%d")
            days_left = (deadline - now).days
            
            progress = min(100, max(0, 100 - (days_left * 5)))
            
            st.markdown(f"**{h['name']}** - {h['deadline']}")
            st.progress(progress / 100, text=f"{days_left} days remaining")
    else:
        st.info("No hackathons to display. Add some first!")

# Footer
st.divider()
st.markdown("""
<div style='text-align: center; opacity: 0.7;'>
    🚀 Built with Streamlit | Hackathon Tracker v1.0
</div>
""", unsafe_allow_html=True)
