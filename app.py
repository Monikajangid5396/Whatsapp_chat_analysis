#streamlit run "c:\Users\Monika\OneDrive\Desktop\Whastspp_chat\app.py"
import streamlit as st
import preprocessor
import helper
import matplotlib.pyplot as plt
import matplotlib as mpl
import seaborn as sns 

# Streamlit App Title
st.sidebar.title("📊 WhatsApp Chat Analyzer")

# File Uploader
uploaded_file = st.sidebar.file_uploader("📂 Upload your exported WhatsApp chat (.txt)")
if uploaded_file is not None:
    bytes_data = uploaded_file.getvalue()
    data = bytes_data.decode("utf-8")
    df = preprocessor.preprocess(data)

    # Show dataframe
    st.dataframe(df)

    # Unique users
    user_list = df['user'].dropna().unique().tolist()
    if 'group_notification' in user_list:
        user_list.remove('group_notification')

    user_list.sort()
    user_list.insert(0, "Overall")

    selected_user = st.sidebar.selectbox("👤 Select a user for analysis", user_list)

    if st.sidebar.button("Show Analysis"):
        # Fetch stats
        num_messages = helper.fetch_stats(selected_user, df)
        media_count = helper.fetch_media_count(selected_user, df)
        links_count = helper.fetch_links_count(selected_user, df)
        words_count = helper.fetch_words_count(selected_user, df)

        # Display Top Stats
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            st.header("Total Messages")
            st.title(num_messages)

        with col2:
            st.header("Total Users")
            if selected_user == 'Overall':
                st.title(len(user_list) - 1)
            else:
                st.title(1)

        with col3:
            st.header("Total Media")
            st.title(media_count)

        with col4:
            st.header("Links Shared")
            st.title(links_count)

        with col5:
            st.header("Total Words")
            st.title(words_count)

        # Monthly Timeline
        st.title("📅 Monthly Timeline")
        timeline = helper.monthly_timeline(selected_user, df)
        fig, ax = plt.subplots()
        ax.plot(timeline['time'], timeline['message'], marker='o', color='tab:green')
        plt.xticks(rotation=90)
        ax.set_xlabel("Time")
        ax.set_ylabel("Messages")
        st.pyplot(fig)

        # Daily Timeline
        st.title("📅 Daily Timeline")
        daily_timeline = helper.daily_timeline(selected_user, df)
        fig, ax = plt.subplots()
        ax.plot(daily_timeline['only_date'], daily_timeline['message'], marker='o', color='black')
        plt.xticks(rotation=90)
        ax.set_xlabel("Date")
        ax.set_ylabel("Messages")
        st.pyplot(fig)
        
        # Activity Map
        st.title('Activity Map')
        col1, col2 = st.columns(2)
        with col1:
            st.header("Most busy day")
            busy_day = helper.week_activity_map(selected_user, df)
            fig, ax = plt.subplots()
            ax.bar(busy_day.index, busy_day.values, color='purple')
            st.pyplot(fig)
        with col2:
            st.header("Most busy month")
            busy_month = helper.month_activity_map(selected_user, df)
            fig, ax = plt.subplots()
            ax.bar(busy_month.index, busy_month.values, color='orange')
            plt.xticks(rotation='vertical')
            st.pyplot(fig)

        # Activity Heatmap
        st.title("Weekly Activity Map")
        user_heatmap = helper.activity_heatmap(selected_user, df)
        if user_heatmap is not None and not user_heatmap.empty:
            fig, ax = plt.subplots()
            ax = sns.heatmap(user_heatmap, cmap="YlGnBu")
            st.pyplot(fig)
        else:
            st.info("No activity heatmap available for this user.")

        # Most Busy Users (Only for Overall)
        if selected_user == 'Overall':
            st.title("👥 Most Busy Users")
            x, new_df = helper.most_busy_users(df)

            col1, col2 = st.columns(2)
            with col1:
                fig, ax = plt.subplots(figsize=(8, 5))
                ax.bar(x.index, x.values, color='green')
                plt.xticks(rotation=45)
                ax.set_ylabel("Messages")
                st.pyplot(fig)

            with col2:
                st.dataframe(new_df)

        # Wordcloud
        st.title("☁️ WordCloud")
        df_wc = helper.create_wordcloud(selected_user, df)
        fig, ax = plt.subplots()
        ax.imshow(df_wc, interpolation="bilinear")
        ax.axis("off")
        st.pyplot(fig)

        # Most Common Words
        st.title("📝 Most Common Words")
        most_common_df = helper.most_common_words(selected_user, df)
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.barh(most_common_df['Word'], most_common_df['Count'], color="skyblue")
        plt.xticks(rotation=45)
        st.pyplot(fig)
        st.dataframe(most_common_df)

        # Emoji Analysis
        st.title("😀 Emoji Analysis")
        emojis_df = helper.emoji_helper(selected_user, df)

        # Set emoji font
        mpl.rcParams['font.family'] = 'Segoe UI Emoji'  # Windows
        # mpl.rcParams['font.family'] = 'Noto Color Emoji'  # Linux
        # mpl.rcParams['font.family'] = 'Apple Color Emoji'  # macOS

        col1, col2 = st.columns(2)
        with col1:
            st.dataframe(emojis_df)

        with col2:
            fig, ax = plt.subplots(figsize=(7, 7))
            ax.pie(
                emojis_df[1].head(),
                labels=emojis_df[0].head(),
                autopct="%0.2f%%",
                textprops={'fontsize': 14}  # smaller so emojis don't overlap
            )
            st.pyplot(fig)
