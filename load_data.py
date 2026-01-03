"""
Data Loading Script for CourseOptions Chatbot
Loads university, course, and scholarship data into ChromaDB
"""

import json
import chromadb
from chromadb.utils import embedding_functions
import os

def load_sample_data():
    """Create sample data based on courseoptions.com structure"""
    
    sample_data = {
        "universities": [
            {
                "name": "Birmingham City University",
                "location": "Birmingham, England",
                "established": "1992",
                "description": "Premier institution dedicated to delivering high-quality, industry-relevant education",
                "campuses": ["City Centre Campus", "Faculty of Health Campus"],
                "popular_courses": ["Business", "Arts", "Engineering", "Health"],
                "facilities": "State-of-the-art facilities for business and creative arts",
                "undergraduate_fees": "£14,000 - £16,000 per year",
                "postgraduate_fees": "£15,000 - £18,000 per year"
            },
            {
                "name": "Ulster University",
                "location": "Northern Ireland (Belfast, Coleraine, Derry, Jordanstown)",
                "established": "1865",
                "description": "Leading university in UK and largest in Northern Ireland, awarded University of the Year 2024",
                "campuses": ["Belfast", "Coleraine", "Derry~Londonderry", "Jordanstown", "London", "Birmingham", "Qatar"],
                "popular_courses": ["Business", "Engineering", "Computing", "Law", "Health", "Creative Industries"],
                "international_students": "12% of student body",
                "undergraduate_fees": "£17,010 per year",
                "postgraduate_fees": "£15,000 - £20,000 per year",
                "special_features": "Career-driven learning with placements, live projects, and industry input"
            }
        ],
        "courses": [
            {
                "name": "BSc (Hons) Computer Science",
                "university": "Ulster University",
                "level": "Undergraduate",
                "duration": "3-4 years",
                "mode": "Full-time",
                "entry_requirements": {
                    "academic": "High school diploma, A-Levels, IB or equivalent",
                    "english": "IELTS 6.0 (no band below 5.5) or equivalent"
                }
            },
            {
                "name": "MSc International Business with Data Analytics",
                "university": "Ulster University",
                "level": "Postgraduate",
                "duration": "1 year",
                "mode": "Full-time",
                "entry_requirements": {
                    "academic": "Bachelor's degree (UK 2:2 equivalent)",
                    "english": "IELTS 6.5 (no band below 6.0) or equivalent"
                }
            }
        ],
        "scholarships": [
            {
                "name": "International Excellence Scholarship",
                "university": "Ulster University",
                "amount": "Up to £3,000",
                "eligibility": "International students with excellent academic records",
                "application_deadline": "Varies by intake"
            }
        ],
        "general_info": {
            "uk_study_benefits": [
                "World-class education system",
                "Shorter course duration compared to other countries",
                "Post-study work visa opportunities (2 years for undergrad/master, 3 years for PhD)",
                "Cultural diversity and international exposure",
                "Strong research opportunities",
                "English language proficiency development"
            ],
            "application_process": [
                "Research universities and courses",
                "Check entry requirements",
                "Prepare required documents (transcripts, English test, personal statement, references)",
                "Submit application through UCAS (undergraduate) or directly to university (postgraduate)",
                "Receive offer letter",
                "Pay deposit and accept offer",
                "Apply for CAS (Confirmation of Acceptance for Studies)",
                "Apply for student visa",
                "Arrange accommodation and travel"
            ],
            "visa_requirements": {
                "documents": [
                    "CAS from university",
                    "Valid passport",
                    "Bank statements showing sufficient funds",
                    "English language certificate",
                    "Tuberculosis test results (if applicable)",
                    "Academic documents"
                ],
                "financial_proof": "Tuition fees + £1,334 per month for London, £1,023 per month for outside London (9 months)"
            }
        }
    }
    
    return sample_data


def create_documents_from_data(data):
    """Convert structured data into documents for vector database"""
    
    documents = []
    
    # University documents
    for uni in data["universities"]:
        doc_content = f"""
University: {uni['name']}
Location: {uni['location']}
Established: {uni['established']}
Description: {uni['description']}
Campuses: {', '.join(uni['campuses'])}
Popular Courses: {', '.join(uni['popular_courses'])}
Undergraduate Fees: {uni.get('undergraduate_fees', 'Contact university')}
Postgraduate Fees: {uni.get('postgraduate_fees', 'Contact university')}
{f"Special Features: {uni.get('special_features', '')}" if 'special_features' in uni else ''}
        """.strip()
        
        documents.append({
            "content": doc_content,
            "metadata": {
                "type": "university",
                "name": uni['name'],
                "location": uni['location']
            }
        })
    
    # Course documents
    for course in data["courses"]:
        doc_content = f"""
Course: {course['name']}
University: {course['university']}
Level: {course['level']}
Duration: {course['duration']}
Mode: {course['mode']}
Academic Requirements: {course['entry_requirements']['academic']}
English Requirements: {course['entry_requirements']['english']}
        """.strip()
        
        documents.append({
            "content": doc_content,
            "metadata": {
                "type": "course",
                "name": course['name'],
                "university": course['university'],
                "level": course['level']
            }
        })
    
    # Scholarship documents
    for scholarship in data["scholarships"]:
        doc_content = f"""
Scholarship: {scholarship['name']}
University: {scholarship['university']}
Amount: {scholarship['amount']}
Eligibility: {scholarship['eligibility']}
Deadline: {scholarship['application_deadline']}
        """.strip()
        
        documents.append({
            "content": doc_content,
            "metadata": {
                "type": "scholarship",
                "name": scholarship['name'],
                "university": scholarship['university']
            }
        })
    
    # General information documents
    doc_content = f"""
Benefits of studying in the UK:
{chr(10).join('- ' + benefit for benefit in data['general_info']['uk_study_benefits'])}

Application Process:
{chr(10).join(f"{i+1}. {step}" for i, step in enumerate(data['general_info']['application_process']))}
    """.strip()
    
    documents.append({
        "content": doc_content,
        "metadata": {
            "type": "general_info",
            "category": "study_benefits_and_process"
        }
    })
    
    # Visa requirements
    visa_info = data['general_info']['visa_requirements']
    doc_content = f"""
UK Student Visa Requirements:
Required Documents:
{chr(10).join('- ' + doc for doc in visa_info['documents'])}

Financial Proof Required:
{visa_info['financial_proof']}
    """.strip()
    
    documents.append({
        "content": doc_content,
        "metadata": {
            "type": "general_info",
            "category": "visa_requirements"
        }
    })
    
    return documents


def load_data_to_chromadb(documents, db_path="./chroma_db"):
    """Load documents into ChromaDB"""
    
    print(f"Initializing ChromaDB at {db_path}...")
    
    # Initialize ChromaDB
    client = chromadb.PersistentClient(path=db_path)
    embedding_function = embedding_functions.DefaultEmbeddingFunction()
    
    # Delete existing collection if it exists
    try:
        client.delete_collection("courseoptions_knowledge")
        print("Deleted existing collection")
    except:
        pass
    
    # Create new collection
    collection = client.create_collection(
        name="courseoptions_knowledge",
        embedding_function=embedding_function
    )
    
    print(f"Loading {len(documents)} documents...")
    
    # Add documents to collection
    for i, doc in enumerate(documents):
        try:
            collection.add(
                documents=[doc['content']],
                metadatas=[doc['metadata']],
                ids=[f"doc_{i}"]
            )
            print(f"  Loaded document {i+1}/{len(documents)}: {doc['metadata'].get('name', doc['metadata'].get('category', 'N/A'))}")
        except Exception as e:
            print(f"  Error loading document {i}: {e}")
    
    print(f"\n✓ Successfully loaded {len(documents)} documents into ChromaDB!")
    print(f"  Database location: {db_path}")
    
    return collection


def main():
    """Main function to load data"""
    
    print("=" * 60)
    print("CourseOptions Chatbot - Data Loading Script")
    print("=" * 60)
    print()
    
    # Load sample data
    print("Step 1: Loading sample data...")
    data = load_sample_data()
    print(f"  ✓ Loaded data for {len(data['universities'])} universities")
    print(f"  ✓ Loaded {len(data['courses'])} courses")
    print(f"  ✓ Loaded {len(data['scholarships'])} scholarships")
    print()
    
    # Create documents
    print("Step 2: Converting data to documents...")
    documents = create_documents_from_data(data)
    print(f"  ✓ Created {len(documents)} documents")
    print()
    
    # Load to ChromaDB
    print("Step 3: Loading documents into ChromaDB...")
    collection = load_data_to_chromadb(documents)
    print()
    
    # Verify
    print("Step 4: Verifying data...")
    count = collection.count()
    print(f"  ✓ ChromaDB contains {count} documents")
    print()
    
    print("=" * 60)
    print("Data loading complete! ✓")
    print("=" * 60)
    print()
    print("Next steps:")
    print("1. Start the backend: cd backend && python app.py")
    print("2. Open the frontend: Open frontend/chatbot-widget.html in browser")
    print("3. Start chatting!")
    print()
    print("Note: To add your own data, modify the load_sample_data() function")
    print("      or create a JSON file with your university/course data.")


if __name__ == "__main__":
    main()
