import dash
from dash import dcc, html, Input, Output, State, callback
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from datetime import datetime
import json
import time
from services.openai_service import OpenAIService
from services.data_service import DataService
from config import get_settings

# Initialize settings and services
settings = get_settings()
openai_service = OpenAIService(settings.OPENAI_API_KEY)
data_service = DataService()

# Initialize Dash app
app = dash.Dash(__name__, external_stylesheets=['https://codepen.io/chriddyp/pen/bWLwgP.css'])
app.title = "AI Data Analytics Dashboard"

# App layout
app.layout = html.Div([
    # Header
    html.Div([
        html.H1("AI-Powered Data Analytics Dashboard", 
                style={'textAlign': 'center', 'color': '#2c3e50', 'marginBottom': '30px'}),
        html.P("Ask questions about your data using natural language", 
               style={'textAlign': 'center', 'fontSize': '18px', 'color': '#7f8c8d'})
    ], style={'backgroundColor': '#ecf0f1', 'padding': '20px', 'marginBottom': '20px'}),

    # Main content area
    html.Div([
        # Left panel - Controls
        html.Div([
            html.H3("Data Source", style={'color': '#2c3e50'}),
            
            dcc.Dropdown(
                id='dataset-dropdown',
                options=[
                    {'label': 'Sales Data', 'value': 'sales'},
                    {'label': 'Customer Data', 'value': 'customers'},
                    {'label': 'Marketing Data', 'value': 'marketing'}
                ],
                value='sales',
                style={'marginBottom': '20px'}
            ),
            
            html.H3("Ask AI About Your Data", style={'color': '#2c3e50'}),
            
            dcc.Textarea(
                id='ai-question',
                placeholder='Ask a question about your data (e.g., "What are the sales trends over time?" or "Show me top performing products")',
                style={'width': '100%', 'height': '100px', 'marginBottom': '10px'}
            ),
            
            html.Button('Ask AI', id='ask-ai-btn', 
                       style={'backgroundColor': '#3498db', 'color': 'white', 
                             'border': 'none', 'padding': '10px 20px', 
                             'borderRadius': '5px', 'cursor': 'pointer',
                             'width': '100%', 'marginBottom': '20px'}),
            
            # Loading indicator
            dcc.Loading(
                id="loading",
                children=[html.Div(id="ai-response")],
                type="default",
            ),
            
            # Chat history
            html.H3("Conversation History", style={'color': '#2c3e50'}),
            html.Div(id='chat-history', 
                    style={'height': '200px', 'overflowY': 'scroll', 
                          'border': '1px solid #bdc3c7', 'padding': '10px',
                          'backgroundColor': '#f8f9fa'})
            
        ], style={'width': '30%', 'display': 'inline-block', 'verticalAlign': 'top', 
                 'padding': '20px'}),
        
        # Right panel - Visualizations
        html.Div([
            # Data overview cards
            html.Div(id='data-cards', style={'marginBottom': '20px'}),
            
            # Main chart
            dcc.Graph(id='main-chart'),
            
            # Secondary chart
            dcc.Graph(id='secondary-chart'),
            
            # Data table
            html.H3("Data Preview", style={'color': '#2c3e50'}),
            html.Div(id='data-table')
            
        ], style={'width': '68%', 'float': 'right', 'padding': '20px'})
        
    ]),
    
    # Store components for data
    dcc.Store(id='current-data'),
    dcc.Store(id='chat-store', data=[])
])

@callback(
    Output('current-data', 'data'),
    Input('dataset-dropdown', 'value')
)
def load_data(dataset_name):
    """Load selected dataset"""
    df = data_service.get_dataset(dataset_name)
    return df.to_dict('records')

@callback(
    [Output('data-cards', 'children'),
     Output('main-chart', 'figure'),
     Output('secondary-chart', 'figure'),
     Output('data-table', 'children')],
    Input('current-data', 'data'),
    State('dataset-dropdown', 'value')
)
def update_dashboard(data, dataset_name):
    """Update dashboard with default visualizations"""
    if not data:
        return [], {}, {}, ""
    
    df = pd.DataFrame(data)
    
    # Data overview cards
    cards = create_overview_cards(df)
    
    # Create default charts based on dataset
    if dataset_name == 'sales':
        main_fig = px.line(df, x='date', y='sales', title='Sales Over Time')
        secondary_fig = px.bar(df.groupby('product').sum().reset_index(), 
                              x='product', y='sales', title='Sales by Product')
    elif dataset_name == 'customers':
        main_fig = px.histogram(df, x='age', title='Customer Age Distribution')
        secondary_fig = px.pie(df, names='segment', title='Customer Segments')
    else:  # marketing
        main_fig = px.scatter(df, x='ad_spend', y='conversions', 
                             title='Ad Spend vs Conversions')
        secondary_fig = px.bar(df, x='channel', y='impressions', 
                              title='Impressions by Channel')
    
    # Data table
    table = create_data_table(df.head(10))
    
    return cards, main_fig, secondary_fig, table

@callback(
    [Output('ai-response', 'children'),
     Output('chat-store', 'data'),
     Output('chat-history', 'children')],
    Input('ask-ai-btn', 'n_clicks'),
    [State('ai-question', 'value'),
     State('current-data', 'data'),
     State('dataset-dropdown', 'value'),
     State('chat-store', 'data')]
)
def handle_ai_question(n_clicks, question, data, dataset_name, chat_history):
    """Handle AI question and update chat"""
    if not n_clicks or not question or not data:
        return "", chat_history, create_chat_history(chat_history)
    
    df = pd.DataFrame(data)
    
    # Get AI response
    try:
        ai_response = openai_service.analyze_data(question, df, dataset_name)
        
        # Update chat history
        new_entry = {
            'timestamp': datetime.now().strftime('%H:%M:%S'),
            'question': question,
            'response': ai_response['text'],
            'chart_suggestion': ai_response.get('chart_suggestion')
        }
        
        chat_history.append(new_entry)
        
        # Keep only last 10 conversations
        if len(chat_history) > 10:
            chat_history = chat_history[-10:]
        
        response_div = html.Div([
            html.H4("AI Analysis:", style={'color': '#27ae60'}),
            html.P(ai_response['text'], style={'backgroundColor': '#d5edda', 
                                             'padding': '10px', 'borderRadius': '5px'})
        ])
        
    except Exception as e:
        response_div = html.Div([
            html.H4("Error:", style={'color': '#e74c3c'}),
            html.P(f"Sorry, I couldn't analyze your question: {str(e)}", 
                   style={'backgroundColor': '#f8d7da', 'padding': '10px', 
                         'borderRadius': '5px'})
        ])
    
    return response_div, chat_history, create_chat_history(chat_history)

def create_overview_cards(df):
    """Create overview cards for the dataset"""
    cards = []
    
    if 'sales' in df.columns:
        total_sales = df['sales'].sum()
        avg_sales = df['sales'].mean()
        cards.extend([
            create_card("Total Sales", f"${total_sales:,.2f}", "#3498db"),
            create_card("Average Sales", f"${avg_sales:.2f}", "#2ecc71")
        ])
    
    if 'customers' in df.columns or 'customer_id' in df.columns:
        customer_col = 'customers' if 'customers' in df.columns else 'customer_id'
        total_customers = df[customer_col].nunique()
        cards.append(create_card("Total Customers", f"{total_customers:,}", "#e74c3c"))
    
    cards.append(create_card("Total Records", f"{len(df):,}", "#f39c12"))
    
    return html.Div(cards, style={'display': 'flex', 'justifyContent': 'space-around'})

def create_card(title, value, color):
    """Create a metric card"""
    return html.Div([
        html.H4(title, style={'margin': '0', 'color': '#2c3e50'}),
        html.H2(value, style={'margin': '10px 0', 'color': color})
    ], style={'backgroundColor': 'white', 'padding': '20px', 'borderRadius': '10px',
             'boxShadow': '0 2px 4px rgba(0,0,0,0.1)', 'textAlign': 'center',
             'minWidth': '150px'})

def create_data_table(df):
    """Create a data table"""
    return html.Table([
        html.Thead([
            html.Tr([html.Th(col) for col in df.columns])
        ]),
        html.Tbody([
            html.Tr([html.Td(df.iloc[i][col]) for col in df.columns])
            for i in range(len(df))
        ])
    ], style={'width': '100%', 'textAlign': 'left'})

def create_chat_history(chat_history):
    """Create chat history display"""
    if not chat_history:
        return html.P("No conversations yet...", style={'color': '#7f8c8d'})
    
    history_items = []
    for entry in chat_history[-5:]:  # Show last 5
        history_items.append(
            html.Div([
                html.Strong(f"[{entry['timestamp']}] Q: ", style={'color': '#2c3e50'}),
                html.Span(entry['question'][:50] + "...", style={'fontSize': '12px'}),
                html.Br(),
                html.Strong("A: ", style={'color': '#27ae60'}),
                html.Span(entry['response'][:100] + "...", style={'fontSize': '12px'}),
                html.Hr()
            ])
        )
    
    return html.Div(history_items)

if __name__ == '__main__':
    app.run_server(debug=True, port=8050)