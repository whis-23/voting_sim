# Streamlit Voting UI Starter

import streamlit as st
from blockchain import Blockchain
import time
import pandas as pd

# Page configuration
st.set_page_config(
    page_title="🔐 Blockchain Voting System",
    page_icon="🔐",
    layout="wide"
)

# Initialize session state
if 'blockchain' not in st.session_state:
    st.session_state.blockchain = Blockchain()
    st.session_state.vote_success = False
    st.session_state.vote_error = ""

# Main title
st.title("🔐 Blockchain-Based Voting System")
st.markdown("A transparent and secure voting system using blockchain technology with Proof-of-Stake consensus")

# Navigation using selection panes instead of dropdown
st.header("Navigation")
nav_cols = st.columns(6)

with nav_cols[0]:
    if st.button("🏠 Home", key="nav_home"):
        st.session_state.current_page = "🏠 Home"

with nav_cols[1]:
    if st.button("🗳️ Vote", key="nav_vote"):
        st.session_state.current_page = "🗳️ Vote"

with nav_cols[2]:
    if st.button("📊 Results", key="nav_results"):
        st.session_state.current_page = "📊 Results"

with nav_cols[3]:
    if st.button("⛓️ Blockchain", key="nav_blockchain"):
        st.session_state.current_page = "⛓️ Blockchain"

with nav_cols[4]:
    if st.button("👥 Users", key="nav_users"):
        st.session_state.current_page = "👥 Users"

with nav_cols[5]:
    if st.button("ℹ️ About", key="nav_about"):
        st.session_state.current_page = "ℹ️ About"

# Set default page if none selected
if 'current_page' not in st.session_state:
    st.session_state.current_page = "🏠 Home"

# Display current page
st.markdown("---")
st.markdown(f"**Current Page:** {st.session_state.current_page}")

# Page content based on selection
page = st.session_state.current_page

if page == "🏠 Home":
    st.header("Welcome to the Blockchain Voting System")
    
    # Display system overview
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Users", len(st.session_state.blockchain.contract.users))
    
    with col2:
        eligible = len([uid for uid in st.session_state.blockchain.contract.users 
                       if st.session_state.blockchain.contract.users[uid] >= 18])
        st.metric("Eligible Voters", eligible)
    
    with col3:
        st.metric("Votes Cast", len(st.session_state.blockchain.contract.voted))
    
    # System features
    st.subheader("System Features")
    features = [
        "✅ 100 simulated users with random ages (18-80)",
        "✅ 5 predefined delegates (D1, D2, D3, D4, D5)",
        "✅ One vote per user enforcement",
        "✅ Age 18+ requirement",
        "✅ User identity anonymization via hashing",
        "✅ Proof-of-Stake validator selection",
        "✅ Smart contract rule enforcement",
        "✅ Immutable blockchain ledger"
    ]
    
    for feature in features:
        st.write(feature)
    
    # Quick stats
    st.subheader("Current Vote Distribution")
    delegate_votes = st.session_state.blockchain.get_delegate_votes()
    
    # Display delegate votes in a clean format
    for delegate, votes in delegate_votes.items():
        st.write(f"**{delegate}**: {votes} votes")

elif page == "🗳️ Vote":
    st.header("🗳️ Cast Your Vote")
    
    # Privacy notice
    st.info("🔒 **Privacy Notice**: Your user ID will be hashed before being stored in the blockchain. Your vote choice (delegate) will be publicly visible, but your identity will remain anonymous.")
    
    # Display current user info
    st.subheader("Select Your User ID")
    
    # Create option panes for user selection
    user_options = [f"USER_{i:03d}" for i in range(1, 101)]
    
    # Group users into columns for better display
    cols = st.columns(5)
    selected_user = None
    
    for i, user_id in enumerate(user_options):
        col_idx = i % 5
        with cols[col_idx]:
            if st.button(user_id, key=f"user_{user_id}"):
                selected_user = user_id
                st.session_state.selected_user = user_id
    
    # Show selected user info
    if 'selected_user' in st.session_state:
        user_id = st.session_state.selected_user
        user_age = st.session_state.blockchain.contract.get_user_age(user_id)
        
        st.info(f"**Selected User:** {user_id} | **Age:** {user_age} years old")
        
        if user_age < 18:
            st.error("❌ This user is not eligible to vote (must be 18 or older)")
        elif user_id in st.session_state.blockchain.contract.voted:
            st.warning("⚠️ This user has already voted")
        else:
            st.success("✅ This user is eligible to vote")
            
            # Voting form
            st.subheader("Select Your Delegate")
            
            # Create option panes for delegate selection
            delegate_cols = st.columns(5)
            selected_delegate = None
            
            for i, delegate in enumerate(['D1', 'D2', 'D3', 'D4', 'D5']):
                with delegate_cols[i]:
                    if st.button(delegate, key=f"delegate_{delegate}"):
                        selected_delegate = delegate
                        st.session_state.selected_delegate = delegate
            
            # Show selected delegate and submit button
            if 'selected_delegate' in st.session_state:
                delegate = st.session_state.selected_delegate
                st.info(f"**Selected Delegate:** {delegate}")
                
                if st.button("🗳️ Submit Vote", type="primary"):
                    try:
                        # Add transaction to blockchain
                        transaction = st.session_state.blockchain.add_transaction(user_id, delegate)
                        st.session_state.vote_success = True
                        st.session_state.vote_error = ""
                        
                        # Mine block immediately
                        new_block = st.session_state.blockchain.mine_block()
                        
                        st.success(f"✅ Vote successfully cast for {delegate}!")
                        st.info(f"Transaction hash: {transaction.voter_hash[:16]}...")
                        st.info(f"Block #{new_block.index} created with validator: {new_block.validator}")
                        
                        # Clear selections after successful vote
                        if 'selected_user' in st.session_state:
                            del st.session_state.selected_user
                        if 'selected_delegate' in st.session_state:
                            del st.session_state.selected_delegate
                        
                    except Exception as e:
                        st.session_state.vote_error = str(e)
                        st.error(f"❌ Error: {e}")
    
    # Display recent transactions
    if st.session_state.blockchain.pending_transactions:
        st.subheader("Recent Transactions")
        for tx in st.session_state.blockchain.pending_transactions:
            st.write(f"Vote for {tx.delegate} | Hash: {tx.voter_hash[:16]}...")

elif page == "📊 Results":
    st.header("📊 Voting Results & Analytics")
    
    # Current vote counts
    delegate_votes = st.session_state.blockchain.get_delegate_votes()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Vote Distribution")
        for delegate, votes in delegate_votes.items():
            st.metric(delegate, votes)
    
    with col2:
        st.subheader("Vote Counts")
        total_votes = sum(delegate_votes.values())
        st.metric("Total Votes Cast", total_votes)
        
        # Calculate percentages
        if total_votes > 0:
            for delegate, votes in delegate_votes.items():
                percentage = (votes / total_votes) * 100
                st.write(f"**{delegate}**: {votes} votes ({percentage:.1f}%)")
    
    # Voting progress
    st.subheader("Voting Progress")
    total_eligible = len([uid for uid in st.session_state.blockchain.contract.users 
                         if st.session_state.blockchain.contract.users[uid] >= 18])
    voted_count = len(st.session_state.blockchain.contract.voted)
    progress = (voted_count / total_eligible) * 100 if total_eligible > 0 else 0
    
    st.progress(progress / 100)
    st.write(f"Progress: {voted_count}/{total_eligible} eligible votes cast ({progress:.1f}%)")
    
    # Voting history table
    if st.session_state.blockchain.chain:
        st.subheader("Voting History")
        voting_history = st.session_state.blockchain.get_voting_history()
        
        if voting_history:
            # Create data for Streamlit table
            table_data = []
            for vote in voting_history:
                timestamp = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(vote['timestamp']))
                table_data.append({
                    'Block': vote['block_index'],
                    'Delegate': vote['delegate'],
                    'Voter Hash': vote['voter_hash'][:16] + '...',
                    'Timestamp': timestamp,
                    'Validator': vote['validator'][:16] + '...' if vote['validator'] != 'genesis' else 'genesis'
                })
            
            # Display as Streamlit table
            df = pd.DataFrame(table_data)
            st.table(df)

elif page == "⛓️ Blockchain":
    st.header("⛓️ Blockchain Explorer")
    
    # Blockchain status
    status = st.session_state.blockchain.get_chain_status()
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Chain Length", status['chain_length'])
    with col2:
        st.metric("Total Blocks", status['total_blocks'])
    with col3:
        st.metric("Pending Transactions", status['pending_transactions'])
    with col4:
        st.metric("Last Block Hash", status['last_block_hash'][:16] + "..." if status['last_block_hash'] else "N/A")
    
    # Block details
    st.subheader("Block Details")
    
    if st.session_state.blockchain.chain:
        for i, block in enumerate(st.session_state.blockchain.chain):
            with st.expander(f"Block #{block.index} - {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(block.timestamp))}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Index:** {block.index}")
                    st.write(f"**Timestamp:** {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(block.timestamp))}")
                    st.write(f"**Previous Hash:** {block.previous_hash[:16]}...")
                    st.write(f"**Validator:** {block.validator}")
                
                with col2:
                    st.write(f"**Hash:** {block.hash[:16]}...")
                    st.write(f"**Transactions:** {len(block.transactions)}")
                    
                    if block.transactions:
                        st.write("**Transaction Details:**")
                        for tx in block.transactions:
                            st.write(f"  - Vote for {tx.delegate} | Hash: {tx.voter_hash[:16]}...")
    
    # Mine block button
    if st.session_state.blockchain.pending_transactions:
        if st.button("⛏️ Mine Block"):
            new_block = st.session_state.blockchain.mine_block()
            if new_block:
                st.success(f"✅ New block #{new_block.index} mined successfully!")
                st.rerun()

elif page == "👥 Users":
    st.header("👥 User Management")
    
    # User statistics
    users = st.session_state.blockchain.contract.get_all_users()
    voted_users = st.session_state.blockchain.contract.get_voted_users()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Users", len(users))
    
    with col2:
        eligible = len([uid for uid in users if users[uid] >= 18])
        st.metric("Eligible Voters", eligible)
    
    with col3:
        st.metric("Users Voted", len(voted_users))
    
    # Privacy notice
    st.info("🔒 **Privacy Notice**: Individual user voting status is hidden to protect anonymity. Only aggregate statistics are shown.")
    
    # User table (without revealing who voted)
    st.subheader("User Demographics")
    
    # Create user dataframe display (age and eligibility only)
    user_table_data = []
    for user_id, age in users.items():
        eligible = "Yes" if age >= 18 else "No"
        user_table_data.append({
            'User ID': user_id,
            'Age': age,
            'Eligible': eligible
        })
    
    # Display as Streamlit table
    user_df = pd.DataFrame(user_table_data)
    st.dataframe(user_df, use_container_width=True)
    
    # Age distribution summary
    st.subheader("Age Distribution Summary")
    age_groups = {"18-25": 0, "26-35": 0, "36-45": 0, "46-55": 0, "56-65": 0, "66+": 0}
    
    for user_id, age in users.items():
        if 18 <= age <= 25:
            age_groups["18-25"] += 1
        elif 26 <= age <= 35:
            age_groups["26-35"] += 1
        elif 36 <= age <= 45:
            age_groups["36-45"] += 1
        elif 46 <= age <= 55:
            age_groups["46-55"] += 1
        elif 56 <= age <= 65:
            age_groups["56-65"] += 1
        else:
            age_groups["66+"] += 1
    
    for age_group, count in age_groups.items():
        st.write(f"**{age_group}**: {count} users")
    
    # Voting privacy explanation
    st.subheader("🔒 How Privacy is Maintained")
    st.markdown("""
    - **User IDs are hashed** before being stored in the blockchain
    - **Individual voting patterns are hidden** - no one can see who voted for whom
    - **Delegate choices are public** - everyone can see vote distribution
    - **Validator identities are hashed** - block creators remain anonymous
    - **User demographics are visible** - age and eligibility for transparency
    - **Voting status is aggregated** - only total counts, not individual status
    """)

elif page == "ℹ️ About":
    st.header("ℹ️ About the System")
    
    st.markdown("""
    ## Blockchain-Based Voting System
    
    A secure and transparent voting mechanism using blockchain technology.
    
    ### Key Features:
    
    - **100 users** with random ages (18-80)
    - **5 delegates** (D1, D2, D3, D4, D5)
    - **One vote per user** enforcement
    - **Age 18+** requirement
    - **User anonymity** via hashing
    - **Proof-of-Stake** consensus
    - **Smart contract** rule enforcement
    
    ### Privacy Features:
    
    - 🔒 User IDs are hashed (SHA-256)
    - 🔒 Individual voting patterns hidden
    - 🔒 Delegate choices are public
    - 🔒 Validator identities are hashed
    - 🔒 Immutable blockchain records
    """)

# Footer
st.markdown("---")
st.markdown("🔐 Blockchain Voting System | Built with Python + Streamlit")