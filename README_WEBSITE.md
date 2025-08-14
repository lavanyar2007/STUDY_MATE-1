# 🎓 StudyMate AI - Modern Web Application

A beautiful, modern web application inspired by the StudyMate AI interface with stunning gradients, interactive features, and responsive design.

## ✨ Features

### 🎨 **Modern Design**
- **Gradient backgrounds** with purple, pink, and blue themes
- **Glass-morphism effects** with backdrop blur
- **Floating animations** and smooth transitions
- **Responsive design** that works on all devices

### 📁 **File Management**
- **Drag & drop PDF upload** with visual feedback
- **File size validation** (200MB limit)
- **File type validation** (PDF only)
- **File list management** with remove functionality

### 🤖 **AI-Powered Interface**
- **Question input area** with modern styling
- **Simulated AI responses** with realistic processing time
- **Source references** with page numbers and similarity scores
- **Interactive notifications** for user feedback

### 🚀 **Interactive Features**
- **Document processing** simulation
- **Real-time file upload** feedback
- **Smooth scrolling** between sections
- **Loading animations** and state management

## 🛠️ **Quick Start**

### Method 1: Python Server (Recommended)
```bash
# Run the built-in server
python server.py
```

### Method 2: Simple HTTP Server
```bash
# Using Python's built-in server
python -m http.server 8000

# Then open: http://localhost:8000
```

### Method 3: Live Server (VS Code)
1. Install "Live Server" extension in VS Code
2. Right-click on `index.html`
3. Select "Open with Live Server"

## 📁 **Project Structure**

```
StudyMate-Website/
├── index.html          # Main HTML structure
├── styles.css          # Modern CSS with gradients & animations
├── script.js           # Interactive JavaScript functionality
├── server.py           # Python development server
└── README_WEBSITE.md   # This file
```

## 🎯 **How to Use**

### 1. **Upload Documents**
- Drag and drop PDF files into the upload area
- Or click "Browse files" to select files
- Files are validated for type (PDF) and size (200MB max)

### 2. **Process Documents**
- Click the orange "PROCESS DOCUMENTS" button
- Wait for processing simulation to complete
- Question section will appear automatically

### 3. **Ask Questions**
- Type your question in the text area
- Click "GET AI-POWERED ANSWER"
- View the generated answer with source references

## 🎨 **Design Features**

### **Color Scheme**
- **Primary**: Purple gradients (`#8b5cf6` to `#7c3aed`)
- **Secondary**: Pink gradients (`#ec4899` to `#be185d`)
- **Accent**: Blue gradients (`#06b6d4` to `#0891b2`)
- **Background**: Dark theme (`#1e1e2e` to `#2d2d44`)

### **Typography**
- **Font**: Inter (Google Fonts)
- **Weights**: 300, 400, 500, 600, 700
- **Modern spacing** and line heights

### **Animations**
- **Floating hero icon** with CSS keyframes
- **Hover effects** on cards and buttons
- **Smooth transitions** on all interactive elements
- **Loading spinners** for processing states

## 🔧 **Customization**

### **Colors**
Edit the CSS variables in `styles.css`:
```css
:root {
    --primary-gradient: linear-gradient(135deg, #8b5cf6 0%, #7c3aed 100%);
    --secondary-gradient: linear-gradient(135deg, #ec4899 0%, #be185d 100%);
    --accent-gradient: linear-gradient(135deg, #06b6d4 0%, #0891b2 100%);
}
```

### **Content**
Modify the text content in `index.html`:
- Hero section title and subtitle
- Feature card descriptions
- Footer text

### **Functionality**
Extend the JavaScript in `script.js`:
- Add real PDF processing
- Integrate with actual AI APIs
- Add more interactive features

## 📱 **Responsive Design**

The website is fully responsive and adapts to:
- **Desktop** (1200px+): Full sidebar layout
- **Tablet** (768px-1199px): Stacked layout
- **Mobile** (< 768px): Single column layout

## 🌟 **Browser Support**

- ✅ **Chrome** 90+
- ✅ **Firefox** 88+
- ✅ **Safari** 14+
- ✅ **Edge** 90+

## 🚀 **Deployment**

### **GitHub Pages**
1. Push to GitHub repository
2. Enable GitHub Pages in repository settings
3. Select source branch (usually `main`)

### **Netlify**
1. Drag and drop the project folder to Netlify
2. Or connect your GitHub repository

### **Vercel**
1. Import project from GitHub
2. Deploy with zero configuration

## 📝 **License**

This project is open source and available under the [MIT License](LICENSE).

## 🤝 **Contributing**

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📞 **Support**

For questions or support:
- Open an issue on GitHub
- Contact the development team

---

**Made with ❤️ and modern web technologies**
