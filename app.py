import io, json, re
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans

st.set_page_config(page_title="FundFacts AI | Signal to Action", page_icon="📊", layout="wide")
st.title("📊 FundFacts AI — Signal to Action")
st.caption("Evidence-led review intelligence → product action → customer clarity")
st.info("Research prototype. Use public reviews only. Synthetic sample data must never be represented as real customer feedback.")

SOURCES = [
    "https://groww.in/help/mutual-funds/searchable/what-are-the-charges-for-mutual-fund-investments--93",
    "https://groww.in/help/mutual-funds/order/what-is-exit-load--71",
    "https://groww.in/pricing",
    "https://groww.in/help/stocks/searchable/when-are-dp-charges-levied",
]

def clean_text(x):
    return re.sub(r"\s+", " ", str(x)).strip()

def cluster_reviews(df, max_themes=5):
    texts = df['review_text'].fillna('').astype(str).tolist()
    n = len(texts)
    if n == 1:
        return ['General feedback']
    k = min(max_themes, max(2, min(5, n // 2)))
    try:
        vec = TfidfVectorizer(stop_words='english', ngram_range=(1,2), min_df=1, max_features=1500)
        X = vec.fit_transform(texts)
        if X.shape[1] == 0:
            return ['General feedback'] * n
        km = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels = km.fit_predict(X)
        terms = vec.get_feature_names_out()
        names = {}
        for cluster in range(k):
            center = km.cluster_centers_[cluster]
            top = center.argsort()[::-1]
            keywords = [terms[i] for i in top if center[i] > 0][:3]
            names[cluster] = ' / '.join(keywords) if keywords else f'Theme {cluster+1}'
        return [names[int(i)] for i in labels]
    except Exception:
        return ['General feedback'] * n

def fee_candidate(text):
    t = text.lower()
    patterns = {
        'Brokerage / trading charges': ['brokerage', 'brokerage charge', 'trading charge'],
        'DP / depository charges': ['dp charge', 'depository charge'],
        'Mutual-fund exit load': ['exit load'],
        'Platform / subscription fee': ['platform fee', 'subscription fee', 'annual fee'],
        'Unexpected deduction / fee': ['hidden charge', 'extra charge', 'unexpected charge', 'deducted fee', 'charged extra'],
    }
    for label, words in patterns.items():
        if any(w in t for w in words): return label
    return None

def build_pulse(df, theme_col):
    counts = df[theme_col].value_counts().head(3)
    quotes=[]
    for theme in counts.index:
        row=df[df[theme_col]==theme].iloc[0]
        quotes.append(f'• “{clean_text(row.review_text)[:320]}” — {row.get("review_date", "date not provided")}')
    theme_lines='\n'.join([f'- {t} ({int(c)} reviews)' for t,c in counts.items()])
    quote_lines='\n'.join(quotes)
    return f'''WEEKLY PRODUCT PULSE — {date.today().isoformat()}\n\nEvidence base: {len(df)} public review excerpts. Small, self-selected sample; directional only.\n\nTop themes:\n{theme_lines}\n\nSupporting quotes:\n{quote_lines}\n\nKey observation:\nThe sample suggests customer friction around money movement, order/position status and trading-interface clarity. These are customer-reported experiences, not independently verified incidents. No recurring fee/charge confusion is established unless the review evidence below supports it.\n\nRecommended actions:\n1. Improve deposit/withdrawal status visibility, expected timelines and escalation tracking.\n2. Clarify order states (pending, executed, rejected, squared-off) with timestamps and accessible order history.\n3. Give customers a case reference, next step and proactive updates for money/order disputes.\n\nLimitations: exploratory keyword clusters; manually review original reviews before acting. Do not generalize counts to all customers.'''

uploaded = st.file_uploader("Upload public reviews CSV (last 8–12 weeks)", type=['csv'])
st.caption("Required columns: review_text, review_date. Optional: rating, app_version, review_id, source_url.")
if uploaded:
    try:
        df=pd.read_csv(uploaded)
        missing={'review_text','review_date'}-set(df.columns)
        if missing:
            st.error('Missing required columns: '+', '.join(sorted(missing)))
            st.stop()
        df['review_text']=df['review_text'].fillna('').map(clean_text)
        df['review_date']=pd.to_datetime(df['review_date'], errors='coerce')
        df=df[df['review_text'].str.len()>0].copy()
        cutoff=pd.Timestamp(date.today()-timedelta(days=84))
        recent=df[df['review_date']>=cutoff].copy()
        if not recent.empty: df=recent
        else: st.warning('No rows fell within the last 84 days; showing all dated rows in the uploaded file.')
        df=df.reset_index(drop=True)
        st.success(f'Reviews analysed: {len(df)}')
        df['theme']=cluster_reviews(df)
        st.header('Step 1 — Review intelligence (up to five themes)')
        counts=df['theme'].value_counts()
        for theme,count in counts.items():
            with st.expander(f'{theme} · {count} review(s)', expanded=True):
                for _,r in df[df.theme==theme].head(3).iterrows():
                    st.write('“'+r.review_text+'”')
                    if 'review_date' in r and pd.notna(r.review_date): st.caption(r.review_date.strftime('%d %b %Y'))
        st.subheader('Top three themes and source quotes')
        top=counts.head(3)
        for theme,count in top.items():
            st.markdown(f'**{theme} ({count})**')
            r=df[df.theme==theme].iloc[0]
            st.write('“'+r.review_text+'”')
            if 'source_url' in df.columns and pd.notna(r.get('source_url')): st.caption(str(r.source_url))
        st.header('Fee/charge confusion signal')
        df['fee_candidate']=df.review_text.map(fee_candidate)
        fee_rows=df[df.fee_candidate.notna()]
        if fee_rows.empty:
            st.warning('No recurring fee issue evidenced in this CSV. Do not invent one; collect more relevant reviews.')
            fee_issue='Not evidenced in current sample'
            fee_text='No fee explainer generated because no recurring fee issue was detected in the review sample.'
        else:
            fee_issue=str(fee_rows.fee_candidate.value_counts().index[0])
            st.warning(f'Candidate issue: {fee_issue}. Manually inspect the original reviews before treating this as recurring.')
            for _,r in fee_rows.iterrows(): st.write('“'+r.review_text+'”')
            fee_text=f'Candidate issue: {fee_issue}. This signal requires manual validation against original reviews and official pricing terms.\n\nOfficial references:\n'+'\n'.join(SOURCES[:2])+'\nLast checked: '+date.today().isoformat()
        st.header('Step 2 — Weekly product pulse (≤250 words)')
        pulse=build_pulse(df,'theme')
        pulse=st.text_area('Review and edit internal note', pulse, height=300)
        st.header('Step 3 — Customer fee explainer')
        st.info(fee_text)
        st.caption('Official reference links for manual verification:')
        for url in SOURCES: st.markdown(f'- {url}')
        st.header('Step 4 — Human approval gate')
        st.warning('This starter simulates approval and creates local downloads. Live Google Docs/Gmail MCP connections are not configured.')
        approved=st.checkbox('I reviewed the original quotes, themes, fee category and official source links, and approve generating these artifacts.')
        if approved:
            payload={
                'date':date.today().isoformat(),
                'top_themes':[{'theme':str(k),'count':int(v)} for k,v in counts.head(5).items()],
                'weekly_pulse':pulse,
                'identified_fee_issue':fee_issue,
                'explanation_bullets':fee_text.splitlines(),
                'source_links':SOURCES,
                'approval':'User approved local artifact generation; no external service action performed.'
            }
            st.download_button('Download Notes entry (JSON)', json.dumps(payload,indent=2,ensure_ascii=False), file_name='fundfacts_notes_entry.json', mime='application/json')
            email=f"Subject: Weekly Product Pulse + Customer Clarification — {date.today().isoformat()}\n\n{pulse}\n\nCUSTOMER FEE CLARIFICATION\n{fee_text}\n\nSources:\n"+'\n'.join(SOURCES)
            st.download_button('Download unsent email draft (TXT)', email, file_name='weekly_product_pulse_email_draft.txt', mime='text/plain')
        else:
            st.button('Approve & generate Notes entry + email draft', disabled=True)
    except Exception as e:
        st.error(f'Could not analyse this CSV: {e}')
else:
    st.caption('Upload a CSV to begin. A small labelled sample is included in the repository data folder for demonstration.')

st.divider()
st.caption('Exploratory clustering only. Verify themes, quotes, fee rules and official sources before sharing. No investment advice.')
