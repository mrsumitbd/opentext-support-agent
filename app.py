import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent / "src"))

from agent.agent import answer
from agent.opentext_client import SessionCookieExpiredError

st.title("OpenText Support Q&A")
question = st.text_input("Ask a support question")

if st.button("Ask") and question.strip():
    try:
        with st.spinner("Searching OpenText support..."):
            result = answer(question.strip())
        st.markdown(result["answer"])
        st.subheader("Sources")
        if result["cited_sources"]:
            for source in result["cited_sources"]:
                st.markdown(
                    f"- [{source['n']}] [{source['title']}]({source['url']})"
                )
        else:
            st.write("No sources cited.")
        if result["unretrieved_citations"]:
            st.warning(
                "The answer contains citations that were not in the retrieved "
                f"results: {', '.join(result['unretrieved_citations'])}"
            )
    except SessionCookieExpiredError as error:
        st.error(str(error))
