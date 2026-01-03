#!/bin/bash

# CourseOptions AI Chatbot - Easy Deployment Script
# This script helps automate the deployment process

echo "=================================================="
echo "CourseOptions AI Chatbot - Deployment Assistant"
echo "=================================================="
echo ""

# Color codes for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

print_info() {
    echo "→ $1"
}

# Check if running in backend directory
if [ ! -f "requirements.txt" ]; then
    print_error "Please run this script from the backend directory"
    echo "Usage: cd backend && bash deploy.sh"
    exit 1
fi

echo "Step 1: Checking Prerequisites"
echo "================================"

# Check Python
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    print_success "Python installed: $PYTHON_VERSION"
    PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
    PYTHON_VERSION=$(python --version)
    print_success "Python installed: $PYTHON_VERSION"
    PYTHON_CMD="python"
else
    print_error "Python not found!"
    echo "Please install Python from: https://www.python.org/downloads/"
    exit 1
fi

# Check pip
if command -v pip3 &> /dev/null; then
    print_success "pip3 installed"
    PIP_CMD="pip3"
elif command -v pip &> /dev/null; then
    print_success "pip installed"
    PIP_CMD="pip"
else
    print_error "pip not found!"
    echo "Please install pip"
    exit 1
fi

echo ""
echo "Step 2: Installing Dependencies"
echo "================================"

print_info "Installing Python packages..."
$PIP_CMD install -r requirements.txt --break-system-packages 2>/dev/null || $PIP_CMD install -r requirements.txt

if [ $? -eq 0 ]; then
    print_success "All dependencies installed"
else
    print_error "Failed to install dependencies"
    exit 1
fi

echo ""
echo "Step 3: Environment Configuration"
echo "=================================="

# Check if .env file exists
if [ ! -f ".env" ]; then
    print_warning ".env file not found"
    
    # Ask for Claude API key
    echo ""
    read -p "Enter your Claude API key (from console.anthropic.com): " CLAUDE_API_KEY
    
    if [ -z "$CLAUDE_API_KEY" ]; then
        print_error "API key is required"
        exit 1
    fi
    
    # Create .env file
    echo "CLAUDE_API_KEY=$CLAUDE_API_KEY" > .env
    echo "FLASK_ENV=production" >> .env
    echo "FLASK_DEBUG=False" >> .env
    
    print_success "Created .env file"
else
    print_success ".env file already exists"
fi

echo ""
echo "Step 4: Loading Sample Data"
echo "==========================="

read -p "Do you want to load sample data now? (y/n): " LOAD_DATA

if [ "$LOAD_DATA" = "y" ] || [ "$LOAD_DATA" = "Y" ]; then
    print_info "Loading sample data..."
    $PYTHON_CMD load_data.py
    
    if [ $? -eq 0 ]; then
        print_success "Sample data loaded successfully"
    else
        print_warning "Sample data loading had issues (you can retry later)"
    fi
else
    print_info "Skipping data loading (you can run 'python load_data.py' later)"
fi

echo ""
echo "Step 5: Testing Backend"
echo "======================="

print_info "Starting test server..."
print_warning "Press Ctrl+C to stop the server"
echo ""

read -p "Start backend server? (y/n): " START_SERVER

if [ "$START_SERVER" = "y" ] || [ "$START_SERVER" = "Y" ]; then
    echo ""
    echo "Starting backend on http://localhost:5000"
    echo "Test health endpoint: http://localhost:5000/api/health"
    echo ""
    print_success "Press Ctrl+C to stop"
    echo ""
    
    $PYTHON_CMD app.py
else
    echo ""
    echo "To start the server manually, run:"
    echo "  $PYTHON_CMD app.py"
fi

echo ""
echo "=================================================="
print_success "Deployment assistant complete!"
echo "=================================================="
echo ""
echo "Next Steps:"
echo "1. Start backend: $PYTHON_CMD app.py"
echo "2. Update frontend with your backend URL"
echo "3. Deploy to Railway/Render for production"
echo "4. Add chat widget to your website"
echo ""
echo "For detailed instructions, see:"
echo "  - deployment/QUICK_START.md"
echo "  - deployment/SETUP_GUIDE.md"
echo ""
print_success "Happy deploying! 🚀"
