import pandas as pd
import re
import emoji
from collections import Counter
from wordcloud import WordCloud
from urlextract import URLExtract


def fetch_stats(selected_user, df):
    if selected_user == 'Overall':
        return df.shape[0]
    else:
        return df[df['user'] == selected_user].shape[0]


def fetch_media_count(selected_user, df):
    if selected_user == 'Overall':
        media_messages = df[df['message'].str.contains('<Media omitted>|image omitted|video omitted|audio omitted', case=False, na=False)]
        return media_messages.shape[0]
    else:
        user_df = df[df['user'] == selected_user]
        media_messages = user_df[user_df['message'].str.contains('<Media omitted>|image omitted|video omitted|audio omitted', case=False, na=False)]
        return media_messages.shape[0]


def fetch_links_count(selected_user, df):
    extractor = URLExtract()
    links = 0
    
    if selected_user == 'Overall':
        for message in df['message']:
            if pd.notna(message):
                urls = extractor.find_urls(message)
                links += len(urls)
    else:
        user_df = df[df['user'] == selected_user]
        for message in user_df['message']:
            if pd.notna(message):
                urls = extractor.find_urls(message)
                links += len(urls)
    
    return links


def most_busy_users(df):
    x = df['user'].value_counts().head()
    df_percent = round(df['user'].value_counts() / df.shape[0] * 100, 2).reset_index().rename(columns={'index': 'name', 'user': 'percent'})
    return x, df_percent


def most_common_words(selected_user, df):
    with open('stop_hinglish.txt', 'r', encoding='utf-8') as f:
        stop_words = set(f.read().splitlines())

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    temp = df[df['user'] != 'group_notification']
    temp = temp[~temp['message'].str.contains('<Media omitted>', case=False, na=False)]

    words = []
    for message in temp['message']:
        clean_msg = re.sub(r'<.*?>', '', message)  # remove HTML tags
        for word in clean_msg.lower().split():
            if word not in stop_words:
                words.append(word)

    most_common_df = pd.DataFrame(Counter(words).most_common(20), columns=['Word', 'Count'])
    return most_common_df


def monthly_timeline(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    df['date'] = pd.to_datetime(df['date'])
    df['year'] = df['date'].dt.year
    df['month_num'] = df['date'].dt.month
    df['month'] = df['date'].dt.strftime('%B')

    timeline = df.groupby(['year', 'month_num', 'month']).count()['message'].reset_index()
    timeline['time'] = timeline['month'] + "-" + timeline['year'].astype(str)

    return timeline


def daily_timeline(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]
    return df.groupby('only_date').count()['message'].reset_index()


def week_activity_map(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]
    return df['day_name'].value_counts()


def month_activity_map(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]
    return df['month'].value_counts()


def activity_heatmap(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    user_heatmap = df.pivot_table(
        index='day_name',
        columns='period',
        values='message',
        aggfunc='count'
    ).fillna(0)

    return user_heatmap   # ✅ FIXED


def fetch_words_count(user, df):
    if user != "Overall":
        df = df[df['user'] == user]

    words = []
    for message in df['message']:
        words.extend(message.split())

    return len(words)


def create_wordcloud(selected_user, df):
    with open('stop_hinglish.txt', 'r', encoding='utf-8') as f:
        stop_words = f.read().split()

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    temp = df[df['user'] != 'group_notification']
    temp = temp[~temp['message'].str.contains('<Media omitted>', case=False, na=False)]

    def remove_stop_words(message):
        return " ".join([word for word in message.lower().split() if word not in stop_words])

    wc = WordCloud(width=500, height=500, min_font_size=10, background_color='white')
    temp['message'] = temp['message'].apply(remove_stop_words)
    df_wc = wc.generate(temp['message'].str.cat(sep=" "))

    return df_wc


def emoji_helper(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    emojis = []
    for message in df['message']:
        emojis.extend([c for c in message if emoji.is_emoji(c)])

    return pd.DataFrame(Counter(emojis).most_common(len(Counter(emojis))))
