from openai import OpenAI
import pandas as pd
import json

class OpenAIService:
    def __init__(self, api_key: str):
        self.client = OpenAI(api_key=api_key)
        self.model = "gpt-3.5-turbo"
    
    def analyze_data(self, question: str, df: pd.DataFrame, dataset_name: str) -> dict:
        """Analyze data using OpenAI and return insights"""
        
        # Prepare data context
        data_info = self._prepare_data_context(df, dataset_name)
        
        # Create system prompt
        system_prompt = f"""You are an expert data analyst. Analyze the provided dataset and answer user questions.
        
Dataset: {dataset_name}
Data Info: {data_info}

Guidelines:
1. Provide clear, actionable insights
2. Use specific numbers from the data when possible
3. Suggest relevant visualizations if appropriate
4. Keep responses concise but informative
5. If the question cannot be answered with available data, explain what additional data would be needed
"""
        
        user_prompt = f"""Question: {question}

Based on the dataset information provided, please analyze and answer this question. Include specific insights and recommendations."""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=500,
                temperature=0.3
            )
            
            ai_response = response.choices[0].message.content.strip()
            
            # Try to suggest chart types based on the question
            chart_suggestion = self._suggest_chart_type(question, df.columns.tolist())
            
            return {
                "text": ai_response,
                "chart_suggestion": chart_suggestion,
                "success": True
            }
            
        except Exception as e:
            return {
                "text": f"Sorry, I couldn't analyze your question due to an error: {str(e)}",
                "chart_suggestion": None,
                "success": False
            }
    
    def _prepare_data_context(self, df: pd.DataFrame, dataset_name: str) -> str:
        """Prepare context about the dataset for the AI"""
        context = []
        
        # Basic info
        context.append(f"Rows: {len(df)}")
        context.append(f"Columns: {len(df.columns)}")
        context.append(f"Column names: {', '.join(df.columns.tolist())}")
        
        # Data types
        dtype_info = []
        for col, dtype in df.dtypes.items():
            dtype_info.append(f"{col}: {dtype}")
        context.append(f"Data types: {', '.join(dtype_info)}")
        
        # Summary statistics for numeric columns
        numeric_cols = df.select_dtypes(include=['number']).columns
        if len(numeric_cols) > 0:
            summary_stats = []
            for col in numeric_cols:
                stats = df[col].describe()
                summary_stats.append(f"{col} (mean: {stats['mean']:.2f}, min: {stats['min']:.2f}, max: {stats['max']:.2f})")
            context.append(f"Numeric summaries: {'; '.join(summary_stats)}")
        
        # Categorical info
        categorical_cols = df.select_dtypes(include=['object']).columns
        if len(categorical_cols) > 0:
            cat_info = []
            for col in categorical_cols:
                unique_count = df[col].nunique()
                cat_info.append(f"{col} ({unique_count} unique values)")
            context.append(f"Categorical columns: {'; '.join(cat_info)}")
        
        # Sample data (first few rows)
        sample_data = df.head(3).to_dict('records')
        context.append(f"Sample data: {json.dumps(sample_data, default=str)}")
        
        return "\n".join(context)
    
    def _suggest_chart_type(self, question: str, columns: list) -> str:
        """Suggest appropriate chart type based on question and columns"""
        question_lower = question.lower()
        
        # Time series patterns
        time_indicators = ['time', 'trend', 'over time', 'timeline', 'date', 'month', 'year']
        if any(indicator in question_lower for indicator in time_indicators):
            return "line_chart"
        
        # Comparison patterns
        comparison_indicators = ['compare', 'vs', 'versus', 'difference', 'top', 'best', 'highest', 'lowest']
        if any(indicator in question_lower for indicator in comparison_indicators):
            return "bar_chart"
        
        # Distribution patterns
        distribution_indicators = ['distribution', 'histogram', 'frequency', 'spread']
        if any(indicator in question_lower for indicator in distribution_indicators):
            return "histogram"
        
        # Relationship patterns
        relationship_indicators = ['relationship', 'correlation', 'scatter', 'vs', 'against']
        if any(indicator in question_lower for indicator in relationship_indicators):
            return "scatter_plot"
        
        # Composition patterns
        composition_indicators = ['breakdown', 'composition', 'percentage', 'share', 'pie']
        if any(indicator in question_lower for indicator in composition_indicators):
            return "pie_chart"
        
        # Default suggestion based on data types
        if len(columns) >= 2:
            return "scatter_plot"
        else:
            return "bar_chart"
    
    def generate_chart_code(self, chart_type: str, df_columns: list, question: str) -> str:
        """Generate Plotly code for suggested chart"""
        
        code_templates = {
            "line_chart": """
# Time series line chart
fig = px.line(df, x='{x_col}', y='{y_col}', title='{title}')
""",
            "bar_chart": """
# Bar chart for comparison
fig = px.bar(df, x='{x_col}', y='{y_col}', title='{title}')
""",
            "histogram": """
# Histogram for distribution
fig = px.histogram(df, x='{x_col}', title='{title}')
""",
            "scatter_plot": """
# Scatter plot for relationships
fig = px.scatter(df, x='{x_col}', y='{y_col}', title='{title}')
""",
            "pie_chart": """
# Pie chart for composition
fig = px.pie(df, names='{names_col}', values='{values_col}', title='{title}')
"""
        }
        
        # This is a simplified version - in a real implementation,
        # you'd use AI to determine the best columns to use
        template = code_templates.get(chart_type, code_templates["bar_chart"])
        
        return template.format(
            x_col=df_columns[0] if df_columns else "x",
            y_col=df_columns[1] if len(df_columns) > 1 else df_columns[0],
            names_col=df_columns[0] if df_columns else "names",
            values_col=df_columns[1] if len(df_columns) > 1 else df_columns[0],
            title=f"Chart based on: {question}"
        )