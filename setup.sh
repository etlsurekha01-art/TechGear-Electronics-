#!/bin/bash

# TechGear Electronics Chatbot Setup Script
# This script sets up the entire project automatically

echo "🤖 TechGear Electronics Customer Support Chatbot"
echo "================================================="
echo ""

# Check Python version
echo "📋 Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "   Found Python $python_version"
echo ""

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "🔧 Creating virtual environment..."
    python3 -m venv venv
    echo "   ✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate
echo "   ✅ Virtual environment activated"
echo ""

# Install dependencies
echo "📦 Installing dependencies..."
pip install --upgrade pip > /dev/null 2>&1
pip install -r requirements.txt
echo "   ✅ Dependencies installed"
echo ""

# Check .env file
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found!"
    echo "   Creating .env from template..."
    cp .env.example .env
    echo ""
    echo "🔑 Please edit .env file and add your Google Gemini API key:"
    echo "   nano .env"
    echo ""
    echo "   Get your API key from: https://aistudio.google.com/app/apikey"
    echo ""
    read -p "Press Enter after you've added your API key..."
else
    echo "✅ .env file found"
fi
echo ""

# Process documents and create vector store
if [ ! -d "chroma_db" ]; then
    echo "🗃️  Creating vector store..."
    python src/process_documents.py
    echo ""
else
    echo "✅ Vector store already exists"
    echo ""
fi

# Final instructions
echo "================================================="
echo "✅ Setup Complete!"
echo "================================================="
echo ""
echo "🚀 To start the chatbot server, run:"
echo "   uvicorn main:app --reload"
echo ""
echo "📖 Then visit:"
echo "   • API Docs: http://localhost:8000/docs"
echo "   • Health Check: http://localhost:8000/health"
echo ""
echo "🧪 To run tests:"
echo "   python tests/test_api.py"
echo ""
echo "📚 For more information, see README.md"
echo ""
