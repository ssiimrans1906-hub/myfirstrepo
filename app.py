import json
import os
from datetime import datetime
from dataclasses import dataclass, asdict, field
from typing import List, Dict, Optional
import uuid


# Data Models
@dataclass
class Mentor:
    name: str
    domain: str
    experience: int
    bio: str
    batch: str
    available_slots: int
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])

@dataclass
class BookingRequest:
    student_name: str
    mentor_id: str
    student_email: str
    message: str
    status: str = "pending"  # pending, accepted, declined
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

@dataclass
class ForumThread:
    title: str
    author: str
    content: str
    replies: List[Dict] = field(default_factory=list)
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

@dataclass
class ForumReply:
    author: str
    content: str
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


# Main Platform Class
class AlumniMentorshipPlatform:
    def __init__(self, data_file="platform_data.json"):
        self.data_file = data_file
        self.mentors: List[Mentor] = []
        self.booking_requests: List[BookingRequest] = []
        self.forum_threads: List[ForumThread] = []
        self.load_data()

    # ============ DATA PERSISTENCE ============
    def load_data(self):
        """Load data from JSON file"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    
                    # Load mentors
                    self.mentors = [Mentor(**m) for m in data.get('mentors', [])]
                    
                    # Load booking requests
                    self.booking_requests = [BookingRequest(**b) for b in data.get('booking_requests', [])]
                    
                    # Load forum threads
                    self.forum_threads = [ForumThread(**t) for t in data.get('forum_threads', [])]
                    
                    print("✓ Data loaded successfully")
            except Exception as e:
                print(f"Error loading data: {e}")
                self.seed_sample_data()
        else:
            self.seed_sample_data()

    def save_data(self):
        """Save data to JSON file"""
        data = {
            'mentors': [asdict(m) for m in self.mentors],
            'booking_requests': [asdict(b) for b in self.booking_requests],
            'forum_threads': [asdict(t) for t in self.forum_threads]
        }
        with open(self.data_file, 'w') as f:
            json.dump(data, f, indent=2)

    def seed_sample_data(self):
        """Seed platform with sample data"""
        sample_mentors = [
            Mentor("Rishabh Kalra", "Data Science", 8, "Expert in ML and AI with 8 years experience", "2015", 3),
            Mentor("Riya Sharma", "Web Development", 6, "Full-stack developer, React and Node.js specialist", "2017", 4),
            Mentor("Rishabh Singh", "Product Management", 7, "Led product teams at startups and corporates", "2016", 2),
            Mentor("Samaira Gupta", "Cloud Architecture", 5, "AWS and Kubernetes expert", "2018", 3),
        ]
        
        sample_threads = [
            ForumThread(
                title="Best practices for transitioning to tech",
                author="Alumni Admin",
                content="Share your experiences on how to successfully transition into the tech industry. What helped you the most?"
            ),
            ForumThread(
                title="Freelancing vs Full-time: Which path to choose?",
                author="Career Advisor",
                content="Let's discuss the pros and cons of freelancing versus taking up a full-time position."
            ),
        ]
        
        self.mentors = sample_mentors
        self.forum_threads = sample_threads
        self.save_data()
        print("✓ Platform seeded with sample data")

    # ============ MENTOR MANAGEMENT ============
    def add_mentor(self, name: str, domain: str, experience: int, bio: str, batch: str, available_slots: int):
        """Add a new mentor to the platform"""
        mentor = Mentor(name, domain, experience, bio, batch, available_slots)
        self.mentors.append(mentor)
        self.save_data()
        print(f"✓ Mentor '{name}' added successfully (ID: {mentor.id})")
        return mentor

    def view_all_mentors(self):
        """Display all mentors"""
        if not self.mentors:
            print("No mentors available yet.")
            return
        
        print("\n" + "="*80)
        print("MENTOR CATALOG".center(80))
        print("="*80)
        for mentor in self.mentors:
            print(f"\n📚 {mentor.name} (ID: {mentor.id})")
            print(f"   Domain: {mentor.domain}")
            print(f"   Experience: {mentor.experience} years")
            print(f"   Batch: {mentor.batch}")
            print(f"   Available Slots: {mentor.available_slots}")
            print(f"   Bio: {mentor.bio}")
            print("-" * 80)

    def search_mentors_by_domain(self, domain: str) -> List[Mentor]:
        """Search mentors by domain"""
        results = [m for m in self.mentors if domain.lower() in m.domain.lower()]
        if results:
            print(f"\n✓ Found {len(results)} mentor(s) in '{domain}':")
            for mentor in results:
                print(f"  - {mentor.name} ({mentor.domain})")
        else:
            print(f"✗ No mentors found in '{domain}'")
        return results

    def get_mentor_by_id(self, mentor_id: str) -> Optional[Mentor]:
        """Get a specific mentor by ID"""
        for mentor in self.mentors:
            if mentor.id == mentor_id:
                return mentor
        return None

    # ============ BOOKING SYSTEM ============
    def book_mentor(self, student_name: str, mentor_id: str, student_email: str, message: str):
        """Create a booking request"""
        mentor = self.get_mentor_by_id(mentor_id)
        
        if not mentor:
            print(f"✗ Mentor with ID '{mentor_id}' not found")
            return None
        
        if mentor.available_slots <= 0:
            print(f"✗ Mentor '{mentor.name}' has no available slots")
            return None
        
        request = BookingRequest(student_name, mentor_id, student_email, message)
        self.booking_requests.append(request)
        self.save_data()
        print(f"✓ Booking request sent to '{mentor.name}' (Request ID: {request.id})")
        return request

    def view_booking_requests(self, status: str = None):
        """View all booking requests, optionally filtered by status"""
        requests = self.booking_requests
        if status:
            requests = [r for r in requests if r.status == status]
        
        if not requests:
            print(f"No booking requests with status '{status}'")
            return
        
        print("\n" + "="*80)
        print(f"BOOKING REQUESTS ({status.upper() if status else 'ALL'})".center(80))
        print("="*80)
        for req in requests:
            mentor = self.get_mentor_by_id(req.mentor_id)
            mentor_name = mentor.name if mentor else "Unknown"
            
            status_symbol = "⏳" if req.status == "pending" else "✅" if req.status == "accepted" else "❌"
            print(f"\n{status_symbol} Request ID: {req.id}")
            print(f"   Student: {req.student_name} ({req.student_email})")
            print(f"   Mentor: {mentor_name}")
            print(f"   Message: {req.message}")
            print(f"   Status: {req.status}")
            print(f"   Date: {req.timestamp}")
            print("-" * 80)

    def accept_booking_request(self, request_id: str):
        """Accept a booking request"""
        for req in self.booking_requests:
            if req.id == request_id:
                if req.status != "pending":
                    print(f"✗ Request is already {req.status}")
                    return
                
                mentor = self.get_mentor_by_id(req.mentor_id)
                if mentor and mentor.available_slots > 0:
                    req.status = "accepted"
                    mentor.available_slots -= 1
                    self.save_data()
                    print(f"✓ Booking request accepted! Mentor '{mentor.name}' notified.")
                    return
                else:
                    print("✗ No available slots")
                    return
        
        print(f"✗ Request with ID '{request_id}' not found")

    def decline_booking_request(self, request_id: str):
        """Decline a booking request"""
        for req in self.booking_requests:
            if req.id == request_id:
                if req.status != "pending":
                    print(f"✗ Request is already {req.status}")
                    return
                
                req.status = "declined"
                self.save_data()
                print(f"✓ Booking request declined.")
                return
        
        print(f"✗ Request with ID '{request_id}' not found")

    # ============ DISCUSSION FORUM ============
    def create_forum_thread(self, title: str, author: str, content: str):
        """Create a new forum thread"""
        thread = ForumThread(title, author, content)
        self.forum_threads.append(thread)
        self.save_data()
        print(f"✓ Thread created: '{title}' (ID: {thread.id})")
        return thread

    def reply_to_thread(self, thread_id: str, author: str, content: str):
        """Add a reply to a forum thread"""
        for thread in self.forum_threads:
            if thread.id == thread_id:
                reply = ForumReply(author, content)
                thread.replies.append(asdict(reply))
                self.save_data()
                print(f"✓ Reply posted to '{thread.title}'")
                return reply
        
        print(f"✗ Thread with ID '{thread_id}' not found")

    def view_forum_threads(self):
        """Display all forum threads with replies"""
        if not self.forum_threads:
            print("No forum threads yet.")
            return
        
        print("\n" + "="*80)
        print("DISCUSSION FORUM".center(80))
        print("="*80)
        for thread in self.forum_threads:
            print(f"\n💬 {thread.title} (ID: {thread.id})")
            print(f"   Author: {thread.author}")
            print(f"   Created: {thread.created_at}")
            print(f"   Content: {thread.content}")
            
            if thread.replies:
                print(f"\n   Replies ({len(thread.replies)}):")
                for i, reply in enumerate(thread.replies, 1):
                    print(f"      {i}. {reply['author']}: {reply['content']}")
                    print(f"         {reply['created_at']}")
            else:
                print("   [No replies yet]")
            print("-" * 80)

    # ============ DASHBOARD ============
    def view_dashboard(self):
        """Display platform statistics"""
        pending_requests = len([r for r in self.booking_requests if r.status == "pending"])
        accepted_requests = len([r for r in self.booking_requests if r.status == "accepted"])
        
        print("\n" + "="*80)
        print("DASHBOARD - PLATFORM STATISTICS".center(80))
        print("="*80)
        
        print(f"\n📊 PLATFORM OVERVIEW")
        print(f"   Total Mentors: {len(self.mentors)}")
        print(f"   Total Booking Requests: {len(self.booking_requests)}")
        print(f"   Total Forum Threads: {len(self.forum_threads)}")
        
        print(f"\n📈 BOOKING STATUS")
        print(f"   Pending Requests: {pending_requests}")
        print(f"   Accepted Requests: {accepted_requests}")
        print(f"   Declined Requests: {len([r for r in self.booking_requests if r.status == 'declined'])}")
        
        print(f"\n👥 MENTOR DOMAINS")
        domains = {}
        for mentor in self.mentors:
            domains[mentor.domain] = domains.get(mentor.domain, 0) + 1
        for domain, count in domains.items():
            print(f"   {domain}: {count}")
        
        print(f"\n💬 FORUM ACTIVITY")
        total_replies = sum(len(t.replies) for t in self.forum_threads)
        print(f"   Threads: {len(self.forum_threads)}")
        print(f"   Total Replies: {total_replies}")
        
        print("\n" + "="*80 + "\n")



def print_menu():
    print("\n" + "="*80)
    print("ALUMNI MENTORSHIP PLATFORM - MAIN MENU".center(80))
    print("="*80)
    print("\n1. VIEW MENTORS")
    print("2. SEARCH MENTORS BY DOMAIN")
    print("3. BOOK A MENTOR")
    print("4. ADD NEW MENTOR")
    print("5. VIEW BOOKING REQUESTS")
    print("6. ACCEPT BOOKING REQUEST")
    print("7. DECLINE BOOKING REQUEST")
    print("8. VIEW FORUM THREADS")
    print("9. CREATE FORUM THREAD")
    print("10. REPLY TO FORUM THREAD")
    print("11. VIEW DASHBOARD")
    print("0. EXIT")
    print("\n" + "="*80)

def main():
    platform = AlumniMentorshipPlatform()
    
    while True:
        print_menu()
        choice = input("\nEnter your choice (0-11): ").strip()
        
        if choice == "1":
            platform.view_all_mentors()
        
        elif choice == "2":
            domain = input("Enter domain to search: ").strip()
            platform.search_mentors_by_domain(domain)
        
        elif choice == "3":
            platform.view_all_mentors()
            mentor_id = input("\nEnter Mentor ID to book: ").strip()
            student_name = input("Enter your name: ").strip()
            student_email = input("Enter your email: ").strip()
            message = input("Enter message (optional): ").strip() or "I'm interested in mentorship"
            platform.book_mentor(student_name, mentor_id, student_email, message)
        
        elif choice == "4":
            name = input("Mentor name: ").strip()
            domain = input("Domain (e.g., Data Science, Web Development): ").strip()
            experience = int(input("Years of experience: ").strip())
            bio = input("Bio: ").strip()
            batch = input("Batch year: ").strip()
            slots = int(input("Available slots: ").strip())
            platform.add_mentor(name, domain, experience, bio, batch, slots)
        
        elif choice == "5":
            status = input("Filter by status (pending/accepted/declined) or press Enter for all: ").strip()
            platform.view_booking_requests(status if status else None)
        
        elif choice == "6":
            request_id = input("Enter Request ID to accept: ").strip()
            platform.accept_booking_request(request_id)
        
        elif choice == "7":
            request_id = input("Enter Request ID to decline: ").strip()
            platform.decline_booking_request(request_id)
        
        elif choice == "8":
            platform.view_forum_threads()
        
        elif choice == "9":
            title = input("Thread title: ").strip()
            author = input("Your name: ").strip()
            content = input("Thread content: ").strip()
            platform.create_forum_thread(title, author, content)
        
        elif choice == "10":
            platform.view_forum_threads()
            thread_id = input("\nEnter Thread ID to reply to: ").strip()
            author = input("Your name: ").strip()
            content = input("Your reply: ").strip()
            platform.reply_to_thread(thread_id, author, content)
        
        elif choice == "11":
            platform.view_dashboard()
        
        elif choice == "0":
            print("\n✓ Thank you for using Alumni Mentorship Platform. Goodbye!")
            break
        
        else:
            print("\n✗ Invalid choice. Please try again.")


if __name__ == "__main__":
    main()