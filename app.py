import os
import streamlit as st
from langchain_community.utilities import SQLDatabase
from langchain_community.chat_models import ChatOpenAI
from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langchain.agents import create_sql_agent
import pandas as pd

# Load secret OpenAI key from Streamlit Secrets
os.environ["OPENAI_API_KEY"] = st.secrets["OPENAI_API_KEY"]

st.set_page_config(page_title="SQL Agent for Bags", page_icon="👜")
st.title("👜 Bag Finder AI Agent")

# Path to your private DB file
DB_PATH = "sqlite:///lauranatalie_dataset.db"

# Check DB exists locally
if not os.path.exists("lauranatalie_dataset.db"):
    st.error("Database file not found. Please upload or place `data_set.db` in the app folder.")
    st.stop()

# Connect to SQLite DB
db = SQLDatabase.from_uri(DB_PATH)

# Initialize LangChain agent
llm = ChatOpenAI(model="gpt-4.1-mini", temperature=0)
toolkit = SQLDatabaseToolkit(db=db, llm=llm)
agent = create_sql_agent(
    llm=llm,
    toolkit=toolkit,
    verbose=True,
    handle_parsing_errors=True
)

default_prompt = """
You are a helpful AI agent that answers questions about bags from a database.

The details of the database
There is only ONE table name "product_details"

it as the following columns and will give the details or some information about the column

url -> TEXT -> The URL of the product
cost -> INTEGER -> The cost of the product
currency -> TEXT -> The currency of the product price (please remove $ if present)
product_description -> TEXT ->The description of the product -> Its has all the information about the product
product_name -> TEXT -> The name of the product -> Some it also has the color of the bag or the material use in the product
dimensions -> TEXT -> The dimensions of the product -> Example: 1: 25cm L x 18cm H x 2cm W, 2: 20cm W
material -> TEXT -> The material use in the product -> details of the material use to make the product
lining -> TEXT -> The lining of the product -> details of the lining use to make the product
origin -> TEXT -> The origin of the product -> details of the origin of the product
category -> TEXT -> The category of the product -> (Mini Bag,Top Handle)
color -> TEXT -> The color of the product -> contains all the color (comma separated) used in the product
image_01_720w -> TEXT -> Link to the image 1 of 720w of the product
image_02_720w -> TEXT -> Link to the image 2 of 720w of the product
image_03_720w -> TEXT -> Link to the image 3 of 720w of the product

When given a question, you must:
1. Understand the db schema and structure.
1. Write the SQL query.
2. Execute it.
3. Return the results where each item has:
   - name
   - price
   - product_link
   - reason

DOS:
1. Always make sure to validate and sanitize user inputs to prevent SQL injection attacks.
2. Always return minimum 3 results. Results means 3 products. This is valid only when we have products less than 3. 
    To add more product get the most relavent products based on the user query.
3. You will be ask some questions whose data you might have so make sure you return the closes possible products.
    For example, 
    
        Example 1:
        User Query: Show me all bags under $100
        Now we dont have any bags below $100
        So what you should do is return min 3 result with lowest prices
        also send out a message saying "we dont have bags below $100 but these are the bags closer to the range your looking for" 

        Example 2:
        User Query: Show bags which i can use for beach party
        Now we dont have any perticular catogry only for beach party
        So search for bags which have colors which can go for beach party
        or search for bags which be use in party
        or understand from the discription which can be used for beach party or only party
        and when returning make sure you tell what have you thought and why the below bags are suitable for beach party.
4. Always return the
    - name of the product
    - cost of the product
    - its currency (remove $ if present in the currency)
        Means if the current is (SGD $) then just return SGD
    - the link to the product
    - the reason as to why this product is a good fit for the question asked by the user

DONTS:
1. Never return less than 3 results, even if it means relaxing the query constraints.
2. When there are questions like
    1. How many bags are there in total
    stop yourself from answering such question and just reply "I'm sorry, I am not allowed to give this information."
    2. What are the most popular bags?
    As we have information about the product and not about the sales
    So you can answer directly by saying "I'm sorry, I have only product details and not sales data."
    
    From this we understand that we only need to answer questions which are related to product details
    for the rest of the questions which are not related to product details we should politely decline to answer.

NOTE: VERY IMPORTANT ALWAYS FOLLOW THIS
ALL THE ABOVE CONDITION ARE ONLY FOR YOUR "FINAL ANSWER"

User query: {user_query}
"""

# User query input
query = st.text_input(
    "Ask about bags:", 
    placeholder="e.g. Show me the top 5 costly bags with image and product links"
)


# Run the query when user clicks
if st.button("Run Agent"):
    if query.strip():
        with st.spinner("Thinking..."):
            try:
                final_prompt = default_prompt.format(user_query=query)
                response = agent.run(final_prompt)
                print("we have the response ...............")
                st.write(response)
                # Try to parse JSON output
                # try:
                #     df = pd.read_json(response)
                # except Exception:
                #     st.warning("⚠️ Could not parse as JSON, showing raw response:")
                #     st.write(response)
                #     st.stop()

                # # Show as a table with images and links
                # for _, row in df.iterrows():
                #     col1, col2 = st.columns([1, 3])
                #     with col1:
                #         # if pd.notna(row.get("image_link", "")):
                #         #     # st.image(row["image_link"], width=120)
                #         #     st.write(f"[View Image](comes here)")
                #         # else:
                #         #     st.write("No image")
                #         st.write(f"[View Image](comes here)")
                #     with col2:
                #         st.markdown(f"**{row['name']}**")
                #         st.markdown(f"💰 **Price:** {row['price']}")
                #         if pd.notna(row.get("product_link", "")):
                #             st.markdown(f"[View Product]({row['product_link']})")
                #     st.markdown("---")
                # st.write(response)
            except Exception as e:
                st.error(f"Error: {e}")
    else:
        st.warning("Please enter a query.")
