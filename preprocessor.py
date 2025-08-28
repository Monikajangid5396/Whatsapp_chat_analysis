import re
import pandas as pd

def preprocess(data):
    # Updated regex pattern to handle both 12-hour and 24-hour formats
    # This pattern handles: DD/MM/YY, HH:MM - or DD/MM/YYYY, HH:MM AM/PM -
    pattern = r'\d{1,2}/\d{1,2}/\d{2,4},\s\d{1,2}:\d{2}(?:\s(?:AM|PM))?\s-\s'
    
    # Split data using the pattern to get individual messages
    messages = re.split(pattern, data)[1:]
    
    # Find all date-time occurrences
    dates = re.findall(pattern, data)
    
    # Create initial DataFrame
    df = pd.DataFrame({'user_message': messages, 'message_date': dates})
    
    # Convert message_date type - handle both formats
    converted_dates = []
    for date_str in df['message_date']:
        date_str = date_str.strip(' - ')  # Remove trailing ' - '
        try:
            # Try 12-hour format first
            if 'AM' in date_str or 'PM' in date_str:
                converted_date = pd.to_datetime(date_str, format='%d/%m/%Y, %I:%M %p')
            else:
                # Try 24-hour format
                converted_date = pd.to_datetime(date_str, format='%d/%m/%Y, %H:%M')
        except:
            # Fallback - try different year format
            try:
                if 'AM' in date_str or 'PM' in date_str:
                    converted_date = pd.to_datetime(date_str, format='%d/%m/%y, %I:%M %p')
                else:
                    converted_date = pd.to_datetime(date_str, format='%d/%m/%y, %H:%M')
            except:
                converted_date = pd.NaT
        
        converted_dates.append(converted_date)
    
    df['date'] = converted_dates
    df.drop(columns=['message_date'], inplace=True)
    
    # Extract users and messages
    users = []
    messages = []
    
    for message in df['user_message']:
        # More robust regex for user extraction
        entry = re.split(r'([\w\W]+?):\s', message, maxsplit=1)
        if len(entry) > 2 and entry[1].strip():  # user name exists
            users.append(entry[1].strip())
            messages.append(entry[2])
        else:
            users.append('group_notification')
            messages.append(entry[0])
    
    df['user'] = users
    df['message'] = messages
    df.drop(columns=['user_message'], inplace=True)
    
    # Add additional time-related columns
    df['month'] = df['date'].dt.month_name()
    df['day'] = df['date'].dt.day
    df['hour'] = df['date'].dt.hour
    df['minute'] = df['date'].dt.minute
    df['only_date'] = df['date'].dt.date
    df['day_name'] = df['date'].dt.day_name()
    
    period=[]
    for hour in df[['day_name','hour']]['hour']:
     if hour==23:
        period.append(str(hour)+ "-" + str('00'))
     elif hour==0:
        period.append(str('00')+ "-" + str(hour+1))
     else:
        period.append(str(hour)+ "-" + str(hour+1))
    df['period']=period
    return df

    # Convert hour to 12-hour format with AM/PM
    def convert_to_12_hour_format(row):
        if pd.isna(row['hour']) or pd.isna(row['minute']):
            return 'Invalid Time'
        
        hour = int(row['hour'])
        minute = int(row['minute'])
        am_pm = 'AM' if hour < 12 else 'PM'
        hour = hour % 12
        hour = hour if hour != 0 else 12  # Convert 0 to 12
        return f"{hour:02d}:{minute:02d} {am_pm}"
    
    df['time_12_hour'] = df.apply(convert_to_12_hour_format, axis=1)
    
    return df