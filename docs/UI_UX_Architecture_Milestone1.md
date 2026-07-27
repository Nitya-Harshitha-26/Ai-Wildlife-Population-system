# UI/UX Architecture Document - Milestone 1
## Wildlife Population Intelligence System

**Version:** 1.0  
**Date:** July 17, 2026  
**Based on:** Software Architecture Document v1.0, Database Architecture Document v1.0  

---

## Table of Contents

1. [Application Navigation](#1-application-navigation)
2. [User Journey](#2-user-journey)
3. [Screen Inventory](#3-screen-inventory)
4. [Dashboard Design](#4-dashboard-design)
5. [Forms](#5-forms)
6. [Tables](#6-tables)
7. [Design System](#7-design-system)
8. [Responsive Design](#8-responsive-design)
9. [Accessibility](#9-accessibility)
10. [Deliverables](#10-deliverables)

---

## 1. Application Navigation

### 1.1 Navigation Structure Overview

The application uses a **sidebar navigation** pattern for desktop and tablet, transitioning to a **bottom navigation bar** for mobile. The navigation is role-based, showing only relevant menu items for each user role.

### 1.2 Sidebar Navigation (Desktop & Tablet)

**Layout**: Fixed sidebar on the left side (280px width), collapsible to icons-only mode (64px width)

**Components**:
- Logo/Brand area at top
- Navigation menu items
- User profile section at bottom
- Collapse/expand toggle button

**Menu Structure**:

```
┌─────────────────────────────────┐
│  🦁 Wildlife Intelligence      │
├─────────────────────────────────┤
│  🏠 Dashboard                  │
│  📋 Surveys                    │
│  📍 Monitoring Sites           │
│  📷 Camera Traps               │
│  🎤 Audio Sensors              │
│  👁️ Observations               │
│  🖼️ Images                     │
│  🎵 Audio                      │
│  🔔 Notifications              │
│  ⚙️ Settings                   │
├─────────────────────────────────┤
│  👤 John Doe                   │
│  📧 john@research.org          │
│  🚪 Logout                    │
└─────────────────────────────────┘
```

### 1.3 Top Navigation Bar

**Purpose**: Global actions and context switching

**Components**:
- Breadcrumb navigation
- Search bar (global search)
- Notification bell with badge
- User dropdown menu
- Theme toggle (light/dark mode)
- Language selector

**Layout**:

```
┌─────────────────────────────────────────────────────────────────┐
│ Dashboard > Surveys > Survey Details    🔍 [Search...] 🔔(3) 👤▼ │
└─────────────────────────────────────────────────────────────────┘
```

### 1.4 Mobile Navigation

**Layout**: Bottom navigation bar with 5 main items

**Components**:
- Fixed bottom navigation bar (56px height)
- Hamburger menu for additional items
- Floating action button (FAB) for primary actions

**Menu Structure**:

```
┌─────────────────────────────────┐
│  [Header with title & menu]     │
│                                 │
│  [Main content area]            │
│                                 │
│  [+ FAB]                        │
├─────────────────────────────────┤
│  🏠  📋  👁️  🔔  👤           │
└─────────────────────────────────┘
```

### 1.5 Role-Based Navigation Visibility

| Menu Item | Researcher | Conservation Officer | Forest Officer | Admin |
|-----------|------------|---------------------|----------------|-------|
| Dashboard | ✓ | ✓ | ✓ | ✓ |
| Surveys | ✓ | ✓ | ✓ | ✓ |
| Monitoring Sites | ✓ | ✓ | ✓ | ✓ |
| Camera Traps | ✓ | ✓ | ✓ | ✓ |
| Audio Sensors | ✓ | ✓ | ✓ | ✓ |
| Observations | ✓ | ✓ | ✓ | ✓ |
| Images | ✓ | ✓ | ✓ | ✓ |
| Audio | ✓ | ✓ | ✓ | ✓ |
| Conservation Priorities | - | ✓ | - | ✓ |
| Patrol Planning | - | - | ✓ | ✓ |
| Threat Monitoring | - | ✓ | ✓ | ✓ |
| User Management | - | - | - | ✓ |
| Audit Logs | - | - | - | ✓ |
| System Settings | - | - | - | ✓ |
| Reports | ✓ | ✓ | ✓ | ✓ |

**Legend**: ✓ = Visible, - = Hidden

**Rationale**: Role-based navigation ensures each user sees only relevant features, reducing cognitive load and improving security by hiding unauthorized functionality.

### 1.6 Navigation States

**Active State**: Highlighted with accent color and left border indicator

**Hover State**: Subtle background color change

**Disabled State**: Grayed out with reduced opacity (for features not available)

**Expanded State**: For nested menu items (if any in future milestones)

---

## 2. User Journey

### 2.1 Complete User Journey for Milestone 1

```
┌─────────────────────────────────────────────────────────────────┐
│                    MILESTONE 1 USER JOURNEY                      │
└─────────────────────────────────────────────────────────────────┘

1. AUTHENTICATION FLOW
   ┌──────────────┐
   │ Landing Page  │
   └──────┬───────┘
          │
          ├─────────────→ [New User] → Registration → Email Verification → Login
          │
          └─────────────→ [Existing User] → Login → Dashboard
                          │
                          ├─ [Forgot Password] → Reset Email → Password Reset → Login
                          │
                          └─ [OAuth2] → Google/Microsoft → Dashboard

2. FIRST-TIME SETUP FLOW
   ┌──────────────┐
   │   Dashboard   │
   └──────┬───────┘
          │
          ├─ [No Surveys] → Create Survey → Create Monitoring Site → 
          │                 Register Devices → Start Data Collection
          │
          └─ [Existing Surveys] → Select Survey → View Sites → 
                              View Observations → Add Data

3. DATA COLLECTION WORKFLOW
   ┌──────────────┐
   │   Dashboard   │
   └──────┬───────┘
          │
          ├─ [New Observation] → Select Survey → Select Site → 
          │                       Choose Type (Image/Audio/Visual) →
          │                       Upload Media → Fill Details → Submit
          │
          ├─ [Quick Image Upload] → Select Device → Upload Images →
          │                       Auto-associate with Site → Submit
          │
          └─ [Quick Audio Upload] → Select Sensor → Upload Audio →
                               Auto-associate with Site → Submit

4. DEVICE MANAGEMENT WORKFLOW
   ┌──────────────┐
   │   Dashboard   │
   └──────┬───────┘
          │
          ├─ [Camera Traps] → View All Devices → Register New Device →
          │                   Fill Device Details → Assign to Site → Save
          │
          └─ [Audio Sensors] → View All Sensors → Register New Sensor →
                              Fill Sensor Details → Assign to Site → Save

5. MONITORING AND REVIEW WORKFLOW
   ┌──────────────┐
   │   Dashboard   │
   └──────┬───────┘
          │
          ├─ [View Observations] → Filter by Date/Site/Species →
          │                       View Details → Edit if Needed → Verify
          │
          ├─ [View Images] → Browse Gallery → Filter by Date/Device →
          │                   View Image Details → View EXIF Data
          │
          └─ [View Audio] → Browse Library → Filter by Date/Sensor →
                           Play Recording → View Waveform

6. ADMIN WORKFLOW (Admin Only)
   ┌──────────────┐
   │   Dashboard   │
   └──────┬───────┘
          │
          ├─ [User Management] → View All Users → Invite New User →
          │                   Assign Role → Send Invite → Monitor Status
          │
          ├─ [Audit Logs] → Filter by Date/User/Action → View Details →
          │                   Export Logs
          │
          └─ [System Settings] → Configure System → Manage Integrations →
                               View Analytics
```

### 2.2 Journey Transitions Explained

#### 2.2.1 Login to Dashboard

**Transition**: User enters credentials → System validates → Redirects to role-specific dashboard

**User Feedback**: 
- Loading spinner during authentication
- Success toast message on successful login
- Error message with specific reason on failure
- Account lockout notification if applicable

**Rationale**: Clear feedback ensures users understand authentication status and any issues preventing login.

#### 2.2.2 Create Survey to Create Monitoring Site

**Transition**: User saves survey → System redirects to site creation → Pre-fills survey reference

**User Feedback**:
- Success message with survey ID
- Auto-redirect to site creation
- Survey context maintained in breadcrumb
- Option to skip site creation and return to dashboard

**Rationale**: Guided workflow ensures users complete related tasks in logical sequence, reducing friction.

#### 2.2.3 Create Monitoring Site to Register Devices

**Transition**: User saves site → System prompts to register devices → Shows device registration options

**User Feedback**:
- Success message with site ID
- Modal prompting for device registration
- Options to register camera trap, audio sensor, or skip
- Site context maintained

**Rationale**: Proactive prompting ensures users don't forget to register devices after creating sites.

#### 2.2.4 Upload Media to Observation Creation

**Transition**: User uploads image/audio → System processes upload → Redirects to observation form with media pre-attached

**User Feedback**:
- Upload progress bar
- Success message with file details
- Auto-populated observation form
- Media thumbnail/preview visible

**Rationale**: Streamlined workflow reduces steps from upload to observation recording.

#### 2.2.5 Observation Submission to Dashboard

**Transition**: User submits observation → System saves → Redirects to dashboard with updated statistics

**User Feedback**:
- Success message with observation ID
- Dashboard statistics auto-refresh
- Notification if endangered species detected
- Option to add another observation

**Rationale**: Immediate feedback and dashboard update provides sense of accomplishment and data visibility.

---

## 3. Screen Inventory

### 3.1 Login Screen

**Purpose**: Authenticate users and provide access to the system

**Target Users**: All users (unauthenticated)

**Components**:
- Logo/Brand header
- Email input field
- Password input field with show/hide toggle
- "Remember me" checkbox
- "Forgot password" link
- "Sign in" button
- "Don't have an account? Sign up" link
- OAuth2 login buttons (Google, Microsoft)
- Version footer

**Cards**:
- Login card centered on screen
- Social login card (optional)

**Forms**:
- Login form with email and password fields

**Buttons**:
- Primary: "Sign in"
- Secondary: "Sign up"
- Link: "Forgot password"
- Social: "Sign in with Google", "Sign in with Microsoft"

**Validation Rules**:
- Email: Valid email format required
- Password: Minimum 8 characters, at least one uppercase, one lowercase, one number

**Error Messages**:
- "Invalid email or password"
- "Account locked. Please try again later"
- "Email not verified. Please check your inbox"

**Empty State**: N/A

**Loading State**: Spinner on button during authentication

**Error State**: Error banner with specific message

**Success State**: Redirect to dashboard with toast message

**Responsive Behavior**:
- Desktop: Centered card (400px width)
- Tablet: Centered card (350px width)
- Mobile: Full-width card with padding

---

### 3.2 Registration Screen

**Purpose**: Allow new users to create accounts

**Target Users**: Unauthenticated users

**Components**:
- Logo/Brand header
- First name input field
- Last name input field
- Email input field
- Password input field with strength indicator
- Confirm password input field
- Organization input field (optional)
- Phone number input field (optional)
- Role selection (if applicable, otherwise auto-assigned)
- Terms of service checkbox
- Privacy policy checkbox
- "Create account" button
- "Already have an account? Sign in" link

**Forms**:
- Registration form with all fields

**Buttons**:
- Primary: "Create account"
- Secondary: "Sign in"

**Validation Rules**:
- First name: Required, 2-100 characters
- Last name: Required, 2-100 characters
- Email: Valid email format, unique
- Password: Minimum 8 characters, at least one uppercase, one lowercase, one number
- Confirm password: Must match password
- Organization: Optional, max 255 characters
- Phone: Optional, valid phone format
- Terms: Must be accepted

**Error Messages**:
- "Email already registered"
- "Passwords do not match"
- "Password must be at least 8 characters"

**Success Message**: "Account created successfully. Please check your email to verify your account."

**Loading State**: Spinner on button during registration

**Responsive Behavior**:
- Desktop: Centered card (500px width)
- Tablet: Centered card (450px width)
- Mobile: Full-width card with padding

---

### 3.3 Forgot Password Screen

**Purpose**: Allow users to initiate password reset

**Target Users**: Unauthenticated users

**Components**:
- Logo/Brand header
- Email input field
- "Send reset link" button
- "Back to login" link
- Instructions text

**Forms**:
- Email input form

**Buttons**:
- Primary: "Send reset link"
- Secondary: "Back to login"

**Validation Rules**:
- Email: Valid email format required

**Success Message**: "If an account exists with this email, a reset link has been sent."

**Loading State**: Spinner on button during submission

**Responsive Behavior**:
- Desktop: Centered card (400px width)
- Tablet: Centered card (350px width)
- Mobile: Full-width card with padding

---

### 3.4 Dashboard Screen

**Purpose**: Provide role-specific overview and quick access to key features

**Target Users**: All authenticated users

**Components**:
- Welcome header with user name
- Statistics cards (4-6 cards depending on role)
- Quick actions section
- Recent activity feed
- Notifications panel
- Charts/graphs (if applicable)
- Upcoming tasks/reminders

**Cards**:
- Total observations
- Active surveys
- Monitoring sites
- Camera traps
- Audio sensors
- Species observed
- Pending verifications (researcher)
- Threat alerts (conservation officer)
- Patrols scheduled (forest officer)
- System health (admin)

**Charts**:
- Observations over time (line chart)
- Species distribution (pie chart)
- Site activity (bar chart)

**Tables**:
- Recent observations (5 rows)
- Recent uploads (5 rows)
- Pending tasks (5 rows)

**Quick Actions**:
- "New Observation"
- "Upload Images"
- "Upload Audio"
- "Create Survey"
- "Register Device"

**Filters**:
- Date range filter for statistics
- Site filter for activity

**Search**:
- Global search bar in top navigation

**Pagination**: N/A (limited to 5 rows in tables)

**Empty State**:
- "No data yet. Start by creating a survey or uploading observations."

**Loading State**: Skeleton cards and charts

**Error State**: Error banner with retry option

**Responsive Behavior**:
- Desktop: 3-column layout for cards, 2-column for charts
- Tablet: 2-column layout for cards, stacked charts
- Mobile: Single column, stacked cards, horizontal scroll for charts

---

### 3.5 User Profile Screen

**Purpose**: Allow users to view and manage their profile information

**Target Users**: All authenticated users

**Components**:
- Profile header with avatar
- Personal information section
- Account settings section
- Security section
- Connected accounts section
- Activity history

**Forms**:
- Profile update form (first name, last name, email, organization, phone)
- Password change form
- MFA setup form

**Buttons**:
- Primary: "Save changes"
- Secondary: "Cancel"
- Danger: "Deactivate account"

**Validation Rules**:
- Email: Valid email format, unique
- Phone: Valid phone format
- Current password: Required for sensitive changes

**Success Message**: "Profile updated successfully"

**Responsive Behavior**:
- Desktop: Two-column layout (form left, activity right)
- Tablet: Stacked layout
- Mobile: Single column, accordion for sections

---

### 3.6 Survey Management Screen

**Purpose**: List and manage wildlife surveys

**Target Users**: All authenticated users

**Components**:
- Page header with "Create Survey" button
- Search bar
- Filter dropdown (status, date range)
- Survey list/table
- Pagination controls

**Tables**:
- Columns: Name, Status, Start Date, End Date, Sites Count, Observations Count, Created By, Actions
- Sorting: Name, Start Date, Status
- Filtering: Status, Date Range, Created By
- Pagination: 20 rows per page
- Bulk Actions: Archive, Delete
- Row Actions: View, Edit, Delete, Archive
- Export Options: CSV, Excel, PDF

**Empty State**:
- "No surveys found. Create your first survey to start monitoring wildlife."

**Loading State**: Skeleton table rows

**Responsive Behavior**:
- Desktop: Full table with all columns
- Tablet: Table with fewer columns, horizontal scroll
- Mobile: Card view instead of table

---

### 3.7 Survey Details Screen

**Purpose**: View and manage individual survey details

**Target Users**: All authenticated users

**Components**:
- Survey header with name and status badge
- Survey information card
- Monitoring sites list
- Statistics cards
- Observations summary
- Action buttons (Edit, Archive, Delete)

**Cards**:
- Survey information (name, description, dates, objective, methodology)
- Statistics (sites, observations, species, images, audio)
- Recent activity

**Tables**:
- Monitoring sites table
- Recent observations table

**Forms**:
- Edit survey form (modal)

**Buttons**:
- Primary: "Edit Survey"
- Secondary: "Add Monitoring Site"
- Danger: "Archive Survey"

**Empty State**:
- Sites: "No monitoring sites yet. Add your first site to begin data collection."
- Observations: "No observations yet. Start collecting data from your monitoring sites."

**Responsive Behavior**:
- Desktop: Two-column layout (info left, sites right)
- Tablet: Stacked layout
- Mobile: Single column, accordion for sections

---

### 3.8 Monitoring Site Management Screen

**Purpose**: List and manage monitoring sites

**Target Users**: All authenticated users

**Components**:
- Page header with "Create Site" button
- Search bar
- Filter dropdown (habitat type, protected area, survey)
- Site list/table
- Map view toggle

**Tables**:
- Columns: Name, Survey, Habitat Type, Protected Area, Elevation, Devices Count, Observations Count, Actions
- Sorting: Name, Elevation, Devices Count
- Filtering: Habitat Type, Protected Area, Survey
- Pagination: 20 rows per page
- Bulk Actions: Archive, Delete
- Row Actions: View, Edit, Delete, Archive
- Export Options: CSV, Excel, PDF

**Map View**:
- Interactive map with site markers
- Marker color by status
- Click marker to view site details

**Empty State**:
- "No monitoring sites found. Create a site to start monitoring wildlife in a specific location."

**Loading State**: Skeleton table rows or map placeholder

**Responsive Behavior**:
- Desktop: Table with map toggle
- Tablet: Table with map toggle
- Mobile: Card view with map below

---

### 3.9 Monitoring Site Details Screen

**Purpose**: View and manage individual monitoring site details

**Target Users**: All authenticated users

**Components**:
- Site header with name and location
- Site information card
- Device list (camera traps, audio sensors)
- Statistics cards
- Observations summary
- Map with site location
- Action buttons

**Cards**:
- Site information (name, description, location, habitat, elevation, area)
- Statistics (devices, observations, species)
- Device summary by type

**Tables**:
- Camera traps table
- Audio sensors table
- Recent observations table

**Forms**:
- Edit site form (modal)

**Buttons**:
- Primary: "Edit Site"
- Secondary: "Add Camera Trap", "Add Audio Sensor"
- Danger: "Archive Site"

**Empty State**:
- Devices: "No devices registered. Add camera traps or audio sensors to this site."
- Observations: "No observations yet. Start collecting data from this site."

**Responsive Behavior**:
- Desktop: Two-column layout (info left, devices right)
- Tablet: Stacked layout
- Mobile: Single column, accordion for sections

---

### 3.10 Camera Trap Management Screen

**Purpose**: List and manage camera trap devices

**Target Users**: All authenticated users

**Components**:
- Page header with "Register Camera Trap" button
- Search bar
- Filter dropdown (status, site, manufacturer)
- Device list/table
- Status summary cards

**Tables**:
- Columns: Device Name, Serial Number, Site, Status, Last Maintenance, Next Maintenance, Images Count, Actions
- Sorting: Device Name, Status, Last Maintenance
- Filtering: Status, Site, Manufacturer
- Pagination: 20 rows per page
- Bulk Actions: Archive, Delete, Schedule Maintenance
- Row Actions: View, Edit, Delete, Schedule Maintenance
- Export Options: CSV, Excel, PDF

**Cards**:
- Status summary (Active, Inactive, Maintenance, Malfunction)

**Empty State**:
- "No camera traps found. Register your first camera trap to start collecting images."

**Loading State**: Skeleton table rows

**Responsive Behavior**:
- Desktop: Full table with all columns
- Tablet: Table with fewer columns, horizontal scroll
- Mobile: Card view instead of table

---

### 3.11 Audio Sensor Management Screen

**Purpose**: List and manage audio sensor devices

**Target Users**: All authenticated users

**Components**:
- Page header with "Register Audio Sensor" button
- Search bar
- Filter dropdown (status, site, manufacturer)
- Device list/table
- Status summary cards

**Tables**:
- Columns: Device Name, Serial Number, Site, Status, Last Maintenance, Next Maintenance, Recordings Count, Actions
- Sorting: Device Name, Status, Last Maintenance
- Filtering: Status, Site, Manufacturer
- Pagination: 20 rows per page
- Bulk Actions: Archive, Delete, Schedule Maintenance
- Row Actions: View, Edit, Delete, Schedule Maintenance
- Export Options: CSV, Excel, PDF

**Cards**:
- Status summary (Active, Inactive, Maintenance, Malfunction)

**Empty State**:
- "No audio sensors found. Register your first audio sensor to start collecting audio recordings."

**Loading State**: Skeleton table rows

**Responsive Behavior**:
- Desktop: Full table with all columns
- Tablet: Table with fewer columns, horizontal scroll
- Mobile: Card view instead of table

---

### 3.12 Wildlife Observation Management Screen

**Purpose**: List and manage wildlife observations

**Target Users**: All authenticated users

**Components**:
- Page header with "Record Observation" button
- Search bar
- Filter dropdown (date range, site, species, observation type, verification status)
- Observation list/table
- Statistics cards

**Tables**:
- Columns: Date, Site, Species, Type, Count, Confidence, Verified By, Actions
- Sorting: Date, Species, Count, Confidence
- Filtering: Date Range, Site, Species, Type, Verification Status
- Pagination: 20 rows per page
- Bulk Actions: Verify, Archive, Delete, Export
- Row Actions: View, Edit, Verify, Delete
- Export Options: CSV, Excel, PDF

**Cards**:
- Statistics (Total observations, Species count, Verified count, Pending verification)

**Empty State**:
- "No observations found. Record your first observation to start building your wildlife database."

**Loading State**: Skeleton table rows

**Responsive Behavior**:
- Desktop: Full table with all columns
- Tablet: Table with fewer columns, horizontal scroll
- Mobile: Card view instead of table

---

### 3.13 Wildlife Image Upload Screen

**Purpose**: Upload wildlife images and associate with observations

**Target Users**: All authenticated users

**Components**:
- Upload area with drag-and-drop
- File selection button
- Progress indicators
- Image preview grid
- Observation association form
- Upload settings (auto-create observation, batch processing)

**Forms**:
- Image metadata form (capture date, location, device)
- Observation association form (site, species, count, notes)

**Buttons**:
- Primary: "Upload Images"
- Secondary: "Cancel"
- Tertiary: "Remove All"

**Validation Rules**:
- File type: JPG, PNG, TIFF only
- File size: Maximum 50MB per image
- Total size: Maximum 500MB per batch

**Progress Indicators**:
- Individual file progress bars
- Overall progress bar
- Upload speed indicator
- Estimated time remaining

**Success Message**: "X images uploaded successfully"

**Error State**:
- Individual file error indicators
- Retry failed uploads button
- Remove failed files button

**Responsive Behavior**:
- Desktop: Grid layout (4 columns)
- Tablet: Grid layout (3 columns)
- Mobile: Grid layout (2 columns)

---

### 3.14 Wildlife Audio Upload Screen

**Purpose**: Upload wildlife audio recordings and associate with observations

**Target Users**: All authenticated users

**Components**:
- Upload area with drag-and-drop
- File selection button
- Progress indicators
- Audio preview with waveform
- Observation association form
- Upload settings

**Forms**:
- Audio metadata form (duration, sample rate, device)
- Observation association form (site, species, notes)

**Buttons**:
- Primary: "Upload Audio"
- Secondary: "Cancel"
- Tertiary: "Remove All"

**Validation Rules**:
- File type: WAV, MP3, FLAC only
- File size: Maximum 100MB per file
- Duration: Maximum 1 hour per file

**Progress Indicators**:
- Individual file progress bars
- Overall progress bar
- Upload speed indicator

**Success Message**: "X audio files uploaded successfully"

**Responsive Behavior**:
- Desktop: List layout with waveform preview
- Tablet: List layout with waveform preview
- Mobile: List layout, waveform on tap

---

### 3.15 Image Gallery Screen

**Purpose**: Browse and view uploaded wildlife images

**Target Users**: All authenticated users

**Components**:
- Gallery grid view
- Filter sidebar (date range, site, device, species)
- Search bar
- Sort options
- View toggle (grid/list)
- Image preview modal
- Bulk selection mode

**Cards**:
- Image thumbnail with metadata overlay
- Hover actions (view, download, delete)

**Filters**:
- Date range picker
- Site dropdown
- Device dropdown
- Species dropdown
- Verification status

**Pagination**: Infinite scroll or load more button

**Empty State**:
- "No images found. Upload your first images to start building your gallery."

**Loading State**: Skeleton image cards

**Responsive Behavior**:
- Desktop: Grid layout (5 columns)
- Tablet: Grid layout (3 columns)
- Mobile: Grid layout (2 columns)

---

### 3.16 Audio Library Screen

**Purpose**: Browse and play uploaded wildlife audio recordings

**Target Users**: All authenticated users

**Components**:
- Audio list with waveform preview
- Filter sidebar (date range, site, sensor, species)
- Search bar
- Sort options
- Audio player with controls
- Download options

**Tables**:
- Columns: File Name, Duration, Site, Sensor, Species, Date, Actions
- Sorting: Date, Duration, Species
- Filtering: Date Range, Site, Sensor, Species
- Pagination: 20 rows per page
- Row Actions: Play, Download, Delete

**Filters**:
- Date range picker
- Site dropdown
- Sensor dropdown
- Species dropdown

**Empty State**:
- "No audio recordings found. Upload your first recordings to start building your audio library."

**Loading State**: Skeleton table rows

**Responsive Behavior**:
- Desktop: Table with waveform preview
- Tablet: Table with waveform preview
- Mobile: List with play button, waveform on tap

---

### 3.17 Notifications Screen

**Purpose**: View and manage system notifications

**Target Users**: All authenticated users

**Components**:
- Notification list
- Filter tabs (All, Unread, Alerts, System)
- Mark all as read button
- Notification detail modal
- Notification settings

**Cards**:
- Notification cards with icon, title, message, timestamp, read status

**Filters**:
- Type tabs (All, Unread, Alerts, System)
- Date range filter

**Pagination**: 20 notifications per page

**Empty State**:
- "No notifications. You're all caught up!"

**Loading State**: Skeleton notification cards

**Responsive Behavior**:
- Desktop: List view with sidebar filters
- Tablet: List view with top filters
- Mobile: List view with filter dropdown

---

### 3.18 Settings Screen

**Purpose**: Manage user and application settings

**Target Users**: All authenticated users

**Components**:
- Settings navigation sidebar
- Settings sections (Profile, Account, Notifications, Display, Privacy)
- Save/Cancel buttons

**Forms**:
- Profile settings form
- Account settings form
- Notification preferences form
- Display settings form (theme, language)
- Privacy settings form

**Buttons**:
- Primary: "Save Changes"
- Secondary: "Cancel"
- Danger: "Reset to Defaults"

**Success Message**: "Settings saved successfully"

**Responsive Behavior**:
- Desktop: Two-column layout (nav left, settings right)
- Tablet: Stacked layout with top tabs
- Mobile: Single column with accordion sections

---

### 3.19 Audit Logs Screen (Admin Only)

**Purpose**: View system audit trail for compliance and security

**Target Users**: Administrators

**Components**:
- Page header
- Search bar
- Filter dropdown (date range, user, action, resource type)
- Audit log table
- Export button

**Tables**:
- Columns: Timestamp, User, Action, Resource Type, Resource ID, IP Address, Status, Details
- Sorting: Timestamp, User, Action
- Filtering: Date Range, User, Action, Resource Type, Status
- Pagination: 50 rows per page
- Row Actions: View Details
- Export Options: CSV, Excel

**Empty State**:
- "No audit logs found for the selected filters."

**Loading State**: Skeleton table rows

**Responsive Behavior**:
- Desktop: Full table with all columns
- Tablet: Table with fewer columns, horizontal scroll
- Mobile: Card view instead of table

---

### 3.20 User Management Screen (Admin Only)

**Purpose**: Manage system users and roles

**Target Users**: Administrators

**Components**:
- Page header with "Invite User" button
- Search bar
- Filter dropdown (role, status, organization)
- User list/table
- Role assignment modal

**Tables**:
- Columns: Name, Email, Role, Organization, Status, Last Login, Actions
- Sorting: Name, Email, Role, Last Login
- Filtering: Role, Status, Organization
- Pagination: 20 rows per page
- Bulk Actions: Activate, Deactivate, Change Role
- Row Actions: View, Edit, Deactivate, Reset Password
- Export Options: CSV, Excel

**Forms**:
- Invite user form (email, role, organization)
- Edit user form
- Change role form

**Buttons**:
- Primary: "Invite User"
- Secondary: "Export"

**Empty State**:
- "No users found. Invite users to collaborate on wildlife monitoring."

**Loading State**: Skeleton table rows

**Responsive Behavior**:
- Desktop: Full table with all columns
- Tablet: Table with fewer columns, horizontal scroll
- Mobile: Card view instead of table

---

## 4. Dashboard Design

### 4.1 Wildlife Researcher Dashboard

**Purpose**: Provide researchers with overview of their surveys, observations, and data collection activities

**Cards**:
- Total Observations (with trend indicator)
- Active Surveys (count)
- Monitoring Sites (count)
- Species Observed (count)
- Images Uploaded (count)
- Audio Recordings (count)
- Pending Verifications (count)

**Charts**:
- Observations Over Time (line chart - last 30 days)
- Species Distribution (pie chart - top 10 species)
- Site Activity (bar chart - observations per site)

**Tables**:
- Recent Observations (5 rows) - Date, Site, Species, Type, Count, Actions
- Recent Uploads (5 rows) - File Name, Type, Date, Status

**Quick Actions**:
- "New Observation"
- "Upload Images"
- "Upload Audio"
- "Create Survey"

**Recent Activities**:
- Survey created by [User]
- 15 observations added to [Site]
- Camera trap registered at [Site]
- 50 images uploaded from [Device]

**Notifications**:
- "5 observations pending verification"
- "Camera trap [Device] needs maintenance"
- "Survey [Survey] ending in 3 days"

**Statistics**:
- This week's observations vs last week
- Species diversity index
- Average observations per site

**Future AI Placeholders**:
- "AI Species Identification" (Coming Soon)
- "Population Estimates" (Coming Soon)
- "Biodiversity Analytics" (Coming Soon)

---

### 4.2 Conservation Officer Dashboard

**Purpose**: Provide conservation officers with threat monitoring, conservation priorities, and restoration recommendations

**Cards**:
- Active Threats (count with severity)
- Endangered Species Sightings (count)
- Conservation Priority Areas (count)
- Habitat Degradation Alerts (count)
- Restoration Projects (count)
- Protected Areas Monitored (count)

**Charts**:
- Threat Trends (line chart - last 6 months)
- Species Status Distribution (pie chart - IUCN categories)
- Conservation Priority by Area (bar chart)

**Tables**:
- Recent Threats (5 rows) - Type, Location, Severity, Date, Actions
- Endangered Species Sightings (5 rows) - Species, Location, Date, Actions

**Quick Actions**:
- "Report Threat"
- "View Conservation Priorities"
- "Plan Restoration"
- "Generate Report"

**Recent Activities**:
- New threat reported at [Location]
- Endangered species [Species] detected at [Site]
- Restoration project [Project] completed
- Habitat degradation detected in [Area]

**Notifications**:
- "Critical: Poaching activity detected in [Area]"
- "Alert: Tiger population decline in [Region]"
- "Reminder: Review conservation priorities for [Area]"

**Statistics**:
- Threat response time
- Conservation project completion rate
- Endangered species encounter rate

**Future AI Placeholders**:
- "AI Threat Detection" (Coming Soon)
- "Conservation Recommendations" (Coming Soon)
- "Habitat Health Assessment" (Coming Soon)

---

### 4.3 Forest Department Officer Dashboard

**Purpose**: Provide forest officers with protected area monitoring, patrol planning, and incident management

**Cards**:
- Protected Areas (count)
- Active Patrols (count)
- Scheduled Patrols (count)
- Incidents Reported (count)
- Wildlife Movement Alerts (count)
- Camera Traps Active (count)
- Audio Sensors Active (count)

**Charts**:
- Patrol Coverage (map with patrol routes)
- Incident Trends (line chart - last 6 months)
- Wildlife Movement Patterns (heatmap)

**Tables**:
- Scheduled Patrols (5 rows) - Area, Route, Date, Status, Actions
- Recent Incidents (5 rows) - Type, Location, Date, Status, Actions

**Quick Actions**:
- "Schedule Patrol"
- "Report Incident"
- "View Patrol Routes"
- "Manage Devices"

**Recent Activities**:
- Patrol completed in [Area]
- New incident reported at [Location]
- Wildlife corridor activity detected
- Device [Device] malfunction detected

**Notifications**:
- "Alert: Illegal activity detected in [Area]"
- "Reminder: Patrol scheduled for [Area] tomorrow"
- "Warning: Device [Device] offline for 24 hours"

**Statistics**:
- Patrol completion rate
- Average response time to incidents
- Device uptime percentage

**Future AI Placeholders**:
- "AI Patrol Optimization" (Coming Soon)
- "Wildlife Movement Prediction" (Coming Soon)
- "Incident Detection" (Coming Soon)

---

### 4.4 Administrator Dashboard

**Purpose**: Provide administrators with system overview, user management, and system health monitoring

**Cards**:
- Total Users (count)
- Active Sessions (count)
- System Health (status)
- Database Storage Used (percentage)
- API Requests Today (count)
- Error Rate (percentage)
- Recent Signups (count)

**Charts**:
- User Growth (line chart - last 6 months)
- API Request Volume (line chart - last 24 hours)
- System Performance (line chart - response times)
- Storage Usage (donut chart by type)

**Tables**:
- Recent User Activity (5 rows) - User, Action, Resource, Time
- System Alerts (5 rows) - Type, Severity, Time, Status
- Failed Jobs (5 rows) - Job Type, Error, Time, Actions

**Quick Actions**:
- "Invite User"
- "View Audit Logs"
- "System Settings"
- "Generate Report"

**Recent Activities**:
- New user [User] registered
- System backup completed
- Database maintenance performed
- API rate limit adjusted

**Notifications**:
- "Alert: High error rate detected on API"
- "Warning: Database storage at 80% capacity"
- "Info: Scheduled maintenance in 24 hours"

**Statistics**:
- Average response time
- System uptime percentage
- Storage growth rate

**Future AI Placeholders**:
- "AI Anomaly Detection" (Coming Soon)
- "Predictive Scaling" (Coming Soon)
- "Automated Health Monitoring" (Coming Soon)

---

## 5. Forms

### 5.1 Survey Form

**Purpose**: Create or edit wildlife survey

**Fields**:
- Name (Required, Text, 3-255 characters)
- Description (Optional, Text, max 1000 characters)
- Start Date (Required, Date)
- End Date (Optional, Date, must be after start date)
- Status (Required, Select: Active, Completed, Archived, Paused)
- Objective (Optional, Text, max 1000 characters)
- Methodology (Optional, Text, max 1000 characters)

**Required Fields**: Name, Start Date, Status

**Optional Fields**: Description, End Date, Objective, Methodology

**Validation Rules**:
- Name: 3-255 characters, unique
- End Date: Must be after Start Date if provided
- Status: Must be one of the allowed values

**Error Messages**:
- "Survey name is required"
- "Survey name must be between 3 and 255 characters"
- "End date must be after start date"

**Success Message**: "Survey saved successfully"

---

### 5.2 Monitoring Site Form

**Purpose**: Create or edit monitoring site

**Fields**:
- Survey (Required, Select from active surveys)
- Name (Required, Text, 3-255 characters)
- Description (Optional, Text, max 1000 characters)
- Location (Required, Map picker with GPS coordinates)
- Habitat Type (Optional, Select: Forest, Grassland, Wetland, Desert, Mountain, Marine, Urban)
- Protected Area (Optional, Text, max 255 characters)
- Elevation (Optional, Number, meters, >= 0)
- Area Size (Optional, Number, hectares, > 0)
- Climate Zone (Optional, Select: Tropical, Temperate, Arid, Mediterranean, Continental, Polar)
- Accessibility (Optional, Select: Easy, Moderate, Difficult, Remote)

**Required Fields**: Survey, Name, Location

**Optional Fields**: Description, Habitat Type, Protected Area, Elevation, Area Size, Climate Zone, Accessibility

**Validation Rules**:
- Name: 3-255 characters
- Elevation: Must be non-negative if provided
- Area Size: Must be positive if provided

**Error Messages**:
- "Survey is required"
- "Site name is required"
- "Location is required"
- "Elevation must be non-negative"
- "Area size must be positive"

**Success Message**: "Monitoring site saved successfully"

---

### 5.3 Camera Trap Form

**Purpose**: Register or edit camera trap device

**Fields**:
- Monitoring Site (Required, Select from sites)
- Device Name (Required, Text, 3-255 characters)
- Serial Number (Optional, Text, max 100 characters, unique)
- Manufacturer (Optional, Text, max 100 characters)
- Model (Optional, Text, max 100 characters)
- Installation Date (Optional, Date)
- Status (Required, Select: Active, Inactive, Maintenance, Retired, Malfunction)
- Last Maintenance (Optional, Date)
- Next Maintenance (Optional, Date)
- Configuration (Optional, JSON editor for device settings)
- Location Offset (Optional, Map picker for precise location)

**Required Fields**: Monitoring Site, Device Name, Status

**Optional Fields**: Serial Number, Manufacturer, Model, Installation Date, Last Maintenance, Next Maintenance, Configuration, Location Offset

**Validation Rules**:
- Serial Number: Must be unique if provided
- Next Maintenance: Must be after Last Maintenance if both provided

**Error Messages**:
- "Monitoring site is required"
- "Device name is required"
- "Serial number must be unique"

**Success Message**: "Camera trap saved successfully"

---

### 5.4 Audio Sensor Form

**Purpose**: Register or edit audio sensor device

**Fields**:
- Monitoring Site (Required, Select from sites)
- Device Name (Required, Text, 3-255 characters)
- Serial Number (Optional, Text, max 100 characters, unique)
- Manufacturer (Optional, Text, max 100 characters)
- Model (Optional, Text, max 100 characters)
- Installation Date (Optional, Date)
- Status (Required, Select: Active, Inactive, Maintenance, Retired, Malfunction)
- Last Maintenance (Optional, Date)
- Next Maintenance (Optional, Date)
- Configuration (Optional, JSON editor for device settings)
- Location Offset (Optional, Map picker for precise location)

**Required Fields**: Monitoring Site, Device Name, Status

**Optional Fields**: Serial Number, Manufacturer, Model, Installation Date, Last Maintenance, Next Maintenance, Configuration, Location Offset

**Validation Rules**:
- Serial Number: Must be unique if provided
- Next Maintenance: Must be after Last Maintenance if both provided

**Error Messages**:
- "Monitoring site is required"
- "Device name is required"
- "Serial number must be unique"

**Success Message**: "Audio sensor saved successfully"

---

### 5.5 Observation Form

**Purpose**: Record wildlife observation

**Fields**:
- Survey (Required, Select from active surveys)
- Monitoring Site (Required, Select from sites in selected survey)
- Observation Date (Required, DateTime)
- Observation Type (Required, Select: Visual, Image, Audio, Camera Trap, Drone)
- Species (Optional, Select from species database)
- Count (Required, Number, >= 1)
- Confidence (Optional, Number, 0-1, for AI-identified observations)
- Sex (Optional, Select: Male, Female, Unknown, Hermaphrodite)
- Age Class (Optional, Select: Juvenile, Sub-adult, Adult, Senior)
- Behavior (Optional, Text, max 100 characters)
- Weather Conditions (Optional, Text, max 100 characters)
- Notes (Optional, Text, max 2000 characters)

**Required Fields**: Survey, Monitoring Site, Observation Date, Observation Type, Count

**Optional Fields**: Species, Confidence, Sex, Age Class, Behavior, Weather Conditions, Notes

**Validation Rules**:
- Count: Must be >= 1
- Confidence: Must be between 0 and 1 if provided
- Monitoring Site: Must belong to selected Survey

**Error Messages**:
- "Survey is required"
- "Monitoring site is required"
- "Observation date is required"
- "Count must be at least 1"
- "Confidence must be between 0 and 1"

**Success Message**: "Observation recorded successfully"

**Special Behavior**:
- If Observation Type is Image or Audio, show media upload section
- If Species is endangered, show warning and require confirmation
- Auto-populate Observation Date with current time

---

### 5.6 Image Upload Form

**Purpose**: Upload wildlife images with metadata

**Fields**:
- Images (Required, File upload, multiple files)
- Monitoring Site (Required, Select from sites)
- Camera Trap (Optional, Select from devices at selected site)
- Capture Date (Optional, DateTime, auto-populated from EXIF)
- GPS Coordinates (Optional, Map picker, auto-populated from EXIF)
- Auto-create Observation (Checkbox, default checked)
- Observation Notes (Optional, Text, max 2000 characters)

**Required Fields**: Images, Monitoring Site

**Optional Fields**: Camera Trap, Capture Date, GPS Coordinates, Observation Notes

**Validation Rules**:
- Images: JPG, PNG, TIFF only, max 50MB per file, max 500MB total
- GPS Coordinates: Valid coordinates if provided

**Error Messages**:
- "At least one image is required"
- "Invalid file type. Only JPG, PNG, TIFF are allowed"
- "File size exceeds 50MB limit"
- "Total upload size exceeds 500MB limit"

**Success Message**: "X images uploaded successfully"

**Special Behavior**:
- Extract EXIF data automatically
- Show image preview before upload
- Progress bar for each file
- If Auto-create Observation is checked, create observation with default values

---

### 5.7 Audio Upload Form

**Purpose**: Upload wildlife audio recordings with metadata

**Fields**:
- Audio Files (Required, File upload, multiple files)
- Monitoring Site (Required, Select from sites)
- Audio Sensor (Optional, Select from sensors at selected site)
- Capture Date (Optional, DateTime)
- GPS Coordinates (Optional, Map picker)
- Auto-create Observation (Checkbox, default checked)
- Observation Notes (Optional, Text, max 2000 characters)

**Required Fields**: Audio Files, Monitoring Site

**Optional Fields**: Audio Sensor, Capture Date, GPS Coordinates, Observation Notes

**Validation Rules**:
- Audio Files: WAV, MP3, FLAC only, max 100MB per file
- Duration: Maximum 1 hour per file

**Error Messages**:
- "At least one audio file is required"
- "Invalid file type. Only WAV, MP3, FLAC are allowed"
- "File size exceeds 100MB limit"
- "Duration exceeds 1 hour limit"

**Success Message**: "X audio files uploaded successfully"

**Special Behavior**:
- Show waveform preview
- Auto-detect duration and sample rate
- Progress bar for each file
- If Auto-create Observation is checked, create observation with default values

---

### 5.8 Profile Form

**Purpose**: Update user profile information

**Fields**:
- First Name (Required, Text, 2-100 characters)
- Last Name (Required, Text, 2-100 characters)
- Email (Required, Email, unique)
- Organization (Optional, Text, max 255 characters)
- Phone (Optional, Phone format)

**Required Fields**: First Name, Last Name, Email

**Optional Fields**: Organization, Phone

**Validation Rules**:
- Email: Valid email format, unique
- Phone: Valid phone format if provided

**Error Messages**:
- "First name is required"
- "Last name is required"
- "Email is required"
- "Invalid email format"
- "Email already in use"

**Success Message**: "Profile updated successfully"

---

## 6. Tables

### 6.1 Survey Table

**Columns**:
- Name (Text, sortable)
- Status (Badge, filterable)
- Start Date (Date, sortable, filterable)
- End Date (Date, sortable, filterable)
- Sites Count (Number, sortable)
- Observations Count (Number, sortable)
- Created By (Text, filterable)
- Actions (Dropdown menu)

**Sorting**: Name (A-Z, Z-A), Start Date (Newest, Oldest), Status (A-Z, Z-A)

**Filtering**: Status (Active, Completed, Archived, Paused), Date Range, Created By

**Pagination**: 20 rows per page, options: 10, 20, 50, 100

**Bulk Actions**: Archive, Delete

**Row Actions**: View, Edit, Delete, Archive

**Export Options**: CSV, Excel, PDF

---

### 6.2 Monitoring Site Table

**Columns**:
- Name (Text, sortable)
- Survey (Text, filterable)
- Habitat Type (Badge, filterable)
- Protected Area (Text, filterable)
- Elevation (Number, sortable)
- Devices Count (Number, sortable)
- Observations Count (Number, sortable)
- Actions (Dropdown menu)

**Sorting**: Name (A-Z, Z-A), Elevation (Low-High, High-Low), Devices Count (Low-High, High-Low)

**Filtering**: Habitat Type, Protected Area, Survey

**Pagination**: 20 rows per page, options: 10, 20, 50, 100

**Bulk Actions**: Archive, Delete

**Row Actions**: View, Edit, Delete, Archive

**Export Options**: CSV, Excel, PDF

---

### 6.3 Camera Trap Table

**Columns**:
- Device Name (Text, sortable)
- Serial Number (Text, sortable)
- Site (Text, filterable)
- Status (Badge, filterable)
- Last Maintenance (Date, sortable)
- Next Maintenance (Date, sortable)
- Images Count (Number, sortable)
- Actions (Dropdown menu)

**Sorting**: Device Name (A-Z, Z-A), Status (A-Z, Z-A), Last Maintenance (Newest, Oldest)

**Filtering**: Status, Site, Manufacturer

**Pagination**: 20 rows per page, options: 10, 20, 50, 100

**Bulk Actions**: Archive, Delete, Schedule Maintenance

**Row Actions**: View, Edit, Delete, Schedule Maintenance

**Export Options**: CSV, Excel, PDF

---

### 6.4 Audio Sensor Table

**Columns**:
- Device Name (Text, sortable)
- Serial Number (Text, sortable)
- Site (Text, filterable)
- Status (Badge, filterable)
- Last Maintenance (Date, sortable)
- Next Maintenance (Date, sortable)
- Recordings Count (Number, sortable)
- Actions (Dropdown menu)

**Sorting**: Device Name (A-Z, Z-A), Status (A-Z, Z-A), Last Maintenance (Newest, Oldest)

**Filtering**: Status, Site, Manufacturer

**Pagination**: 20 rows per page, options: 10, 20, 50, 100

**Bulk Actions**: Archive, Delete, Schedule Maintenance

**Row Actions**: View, Edit, Delete, Schedule Maintenance

**Export Options**: CSV, Excel, PDF

---

### 6.5 Wildlife Observation Table

**Columns**:
- Date (DateTime, sortable, filterable)
- Site (Text, filterable)
- Species (Text, filterable)
- Type (Badge, filterable)
- Count (Number, sortable)
- Confidence (Number, sortable)
- Verified By (Text, filterable)
- Actions (Dropdown menu)

**Sorting**: Date (Newest, Oldest), Count (Low-High, High-Low), Confidence (Low-High, High-Low)

**Filtering**: Date Range, Site, Species, Type, Verification Status

**Pagination**: 20 rows per page, options: 10, 20, 50, 100

**Bulk Actions**: Verify, Archive, Delete, Export

**Row Actions**: View, Edit, Verify, Delete

**Export Options**: CSV, Excel, PDF

---

### 6.6 User Table (Admin)

**Columns**:
- Name (Text, sortable)
- Email (Text, sortable)
- Role (Badge, filterable)
- Organization (Text, filterable)
- Status (Badge, filterable)
- Last Login (DateTime, sortable)
- Actions (Dropdown menu)

**Sorting**: Name (A-Z, Z-A), Email (A-Z, Z-A), Last Login (Newest, Oldest)

**Filtering**: Role, Status, Organization

**Pagination**: 20 rows per page, options: 10, 20, 50, 100

**Bulk Actions**: Activate, Deactivate, Change Role

**Row Actions**: View, Edit, Deactivate, Reset Password

**Export Options**: CSV, Excel

---

### 6.7 Audit Log Table (Admin)

**Columns**:
- Timestamp (DateTime, sortable, filterable)
- User (Text, filterable)
- Action (Text, filterable)
- Resource Type (Badge, filterable)
- Resource ID (Text)
- IP Address (Text)
- Status (Badge, filterable)
- Actions (Dropdown menu)

**Sorting**: Timestamp (Newest, Oldest), User (A-Z, Z-A), Action (A-Z, Z-A)

**Filtering**: Date Range, User, Action, Resource Type, Status

**Pagination**: 50 rows per page, options: 20, 50, 100

**Row Actions**: View Details

**Export Options**: CSV, Excel

---

## 7. Design System

### 7.1 Color Palette

**Primary Colors**:
- Primary: #2E7D32 (Forest Green)
- Primary Dark: #1B5E20
- Primary Light: #4CAF50
- Primary Faint: #E8F5E9

**Secondary Colors**:
- Secondary: #1976D2 (Ocean Blue)
- Secondary Dark: #0D47A1
- Secondary Light: #42A5F5
- Secondary Faint: #E3F2FD

**Accent Colors**:
- Accent: #FF9800 (Amber)
- Accent Dark: #F57C00
- Accent Light: #FFB74D
- Accent Faint: #FFF3E0

**Neutral Colors**:
- Black: #000000
- Dark Gray: #212121
- Medium Gray: #757575
- Light Gray: #BDBDBD
- Off White: #F5F5F5
- White: #FFFFFF

**Status Colors**:
- Success: #4CAF50
- Warning: #FF9800
- Error: #F44336
- Info: #2196F3

**Role Colors**:
- Researcher: #2196F3 (Blue)
- Conservation Officer: #FF9800 (Orange)
- Forest Officer: #4CAF50 (Green)
- Admin: #9C27B0 (Purple)

**Rationale**: Nature-inspired color palette reflects the wildlife conservation theme. Green as primary color symbolizes nature and environment. Blue secondary color represents water and sky. Amber accent color provides visibility for alerts and warnings.

### 7.2 Typography

**Font Family**:
- Primary: Inter (system-ui, -apple-system, sans-serif)
- Monospace: JetBrains Mono, Consolas, monospace
- Headings: Inter, bold weight

**Font Sizes**:
- H1: 32px (2rem)
- H2: 28px (1.75rem)
- H3: 24px (1.5rem)
- H4: 20px (1.25rem)
- H5: 18px (1.125rem)
- H6: 16px (1rem)
- Body: 16px (1rem)
- Small: 14px (0.875rem)
- XSmall: 12px (0.75rem)

**Font Weights**:
- Regular: 400
- Medium: 500
- Semibold: 600
- Bold: 700

**Line Heights**:
- Tight: 1.25
- Normal: 1.5
- Relaxed: 1.75

**Rationale**: Inter is a modern, highly readable font optimized for screens. Monospace font for code and data ensures alignment. Consistent scale based on modular scale.

### 7.3 Spacing

**Scale**: 4px base unit

**Spacing Tokens**:
- XS: 4px (0.25rem)
- SM: 8px (0.5rem)
- MD: 16px (1rem)
- LG: 24px (1.5rem)
- XL: 32px (2rem)
- 2XL: 48px (3rem)
- 3XL: 64px (4rem)

**Component Spacing**:
- Card padding: 24px (LG)
- Card gap: 16px (MD)
- Section padding: 32px (XL)
- Button padding: 12px 24px (MD LG)
- Input padding: 12px 16px (MD SM)
- Table cell padding: 12px 16px (MD SM)

**Rationale**: Consistent spacing scale ensures visual rhythm and alignment. 4px base unit aligns with 8px grid system common in UI design.

### 7.4 Icons

**Icon Library**: Lucide React

**Icon Categories**:
- Navigation: Home, Menu, Chevron, Arrow
- Actions: Plus, Edit, Delete, Download, Search, Filter
- Status: Check, X, Alert, Info, Warning
- Domain: Camera, Mic, Map, Users, Settings, Bell
- File: File, Image, Audio, Folder, Upload

**Icon Sizes**:
- XS: 16px
- SM: 20px
- MD: 24px
- LG: 32px
- XL: 48px

**Rationale**: Lucide icons are consistent, modern, and optimized for React. Size scale ensures appropriate icon sizing across contexts.

### 7.5 Cards

**Card Styles**:
- Default Card: White background, subtle shadow, rounded corners
- Elevated Card: Higher shadow, used for emphasis
- Bordered Card: Border instead of shadow, for subtle separation
- Interactive Card: Hover effect, used for clickable cards

**Card Properties**:
- Border Radius: 8px
- Padding: 24px
- Shadow: 0 1px 3px rgba(0,0,0,0.12), 0 1px 2px rgba(0,0,0,0.24)
- Background: White
- Border: 1px solid #E0E0E0

**Card Hover**:
- Shadow: 0 4px 6px rgba(0,0,0,0.15), 0 2px 4px rgba(0,0,0,0.12)
- Transform: translateY(-2px)
- Transition: All 0.2s ease

**Rationale**: Cards provide visual grouping and hierarchy. Subtle shadows create depth without distraction.

### 7.6 Buttons

**Button Variants**:
- Primary: Primary color background, white text
- Secondary: Secondary color background, white text
- Outline: Transparent background, primary color border
- Text: Transparent background, primary color text
- Danger: Error color background, white text
- Ghost: Transparent background, gray text

**Button Sizes**:
- Small: 32px height, 12px font, 8px padding
- Medium: 40px height, 14px font, 12px padding
- Large: 48px height, 16px font, 16px padding

**Button States**:
- Normal: Default styling
- Hover: Darker background, slight lift
- Active: Darker background, pressed effect
- Disabled: Gray background, reduced opacity, no cursor
- Loading: Spinner, disabled state

**Button Properties**:
- Border Radius: 6px
- Font Weight: 600 (Semibold)
- Transition: All 0.2s ease

**Rationale**: Clear button hierarchy guides user actions. Disabled state prevents invalid actions. Loading state provides feedback.

### 7.7 Tables

**Table Styles**:
- Header: Gray background, bold text, sortable indicators
- Row: White background, hover effect
- Striped: Alternating row colors
- Bordered: Border between rows

**Table Properties**:
- Border Radius: 8px
- Cell Padding: 12px 16px
- Header Background: #F5F5F5
- Row Hover: #F9F9F9
- Border: 1px solid #E0E0E0

**Table States**:
- Empty: Centered message with illustration
- Loading: Skeleton rows
- Error: Error banner with retry

**Rationale**: Clean table design prioritizes readability. Hover effect indicates interactivity. Striped rows improve readability for wide tables.

### 7.8 Badges

**Badge Variants**:
- Default: Gray background, dark text
- Primary: Primary color background, white text
- Success: Success color background, white text
- Warning: Warning color background, white text
- Error: Error color background, white text
- Info: Info color background, white text

**Badge Sizes**:
- Small: 20px height, 12px font
- Medium: 24px height, 14px font
- Large: 28px height, 16px font

**Badge Properties**:
- Border Radius: 12px (pill shape)
- Font Weight: 600 (Semibold)
- Padding: 4px 12px

**Rationale**: Pill-shaped badges are modern and friendly. Color coding provides immediate visual feedback.

### 7.9 Status Colors

**Status Mapping**:
- Active: Success (#4CAF50)
- Inactive: Gray (#9E9E9E)
- Completed: Success (#4CAF50)
- Pending: Warning (#FF9800)
- Failed: Error (#F44336)
- Verified: Success (#4CAF50)
- Unverified: Warning (#FF9800)
- Endangered: Error (#F44336)
- Threat: Error (#F44336)
- Maintenance: Warning (#FF9800)
- Malfunction: Error (#F44336)

**Rationale**: Consistent color coding across the application ensures users quickly understand status without reading text.

### 7.10 Form Styles

**Input Styles**:
- Default: Border, white background, rounded corners
- Error: Error border, error message below
- Success: Success border, success icon
- Disabled: Gray background, reduced opacity

**Input Properties**:
- Border Radius: 6px
- Border: 1px solid #E0E0E0
- Padding: 12px 16px
- Font Size: 14px
- Focus Border: Primary color, 2px width
- Error Border: Error color, 2px width

**Form Labels**:
- Font Weight: 500 (Medium)
- Color: Dark Gray (#212121)
- Margin Bottom: 4px
- Required Indicator: Red asterisk

**Form Helper Text**:
- Font Size: 12px
- Color: Medium Gray (#757575)
- Margin Top: 4px

**Rationale**: Clear form hierarchy with labels, inputs, and helper text. Focus states indicate interactivity. Error states provide immediate feedback.

### 7.11 Modal Design

**Modal Styles**:
- Overlay: Semi-transparent black background (50% opacity)
- Content: White background, rounded corners, shadow
- Header: Title with close button
- Body: Scrollable content area
- Footer: Action buttons (right-aligned)

**Modal Properties**:
- Border Radius: 12px
- Max Width: 600px
- Shadow: 0 10px 25px rgba(0,0,0,0.2)
- Animation: Fade in and slide up

**Modal Sizes**:
- Small: 400px max width
- Medium: 600px max width (default)
- Large: 800px max width
- Full: 90% viewport width

**Rationale**: Modal focuses user attention on specific task. Overlay dims background to reduce distraction. Animation provides smooth transition.

### 7.12 Toast Notifications

**Toast Styles**:
- Success: Green icon, success color border
- Error: Error icon, error color border
- Warning: Warning icon, warning color border
- Info: Info icon, info color border

**Toast Properties**:
- Border Radius: 8px
- Padding: 16px
- Shadow: 0 4px 12px rgba(0,0,0,0.15)
- Animation: Slide in from right
- Auto-dismiss: 5 seconds (configurable)

**Toast Positions**:
- Top Right (default)
- Top Left
- Bottom Right
- Bottom Left
- Top Center

**Rationale**: Toast notifications provide non-intrusive feedback. Auto-dismiss prevents UI clutter. Multiple toasts stack vertically.

### 7.13 Loading Indicators

**Spinner Styles**:
- Primary Color Spinner: For main loading states
- Gray Spinner: For secondary loading states
- Small Spinner: For inline loading

**Skeleton Styles**:
- Card Skeleton: Rectangular placeholder for cards
- Text Skeleton: Lines of varying width for text
- Image Skeleton: Rectangular placeholder for images
- Table Skeleton: Rows with cell placeholders

**Progress Bar Styles**:
- Determinate: Shows actual progress percentage
- Indeterminate: Animated bar for unknown progress
- Linear: Horizontal bar
- Circular: Circular spinner with percentage

**Rationale**: Loading states provide feedback during operations. Skeleton screens maintain layout while loading. Progress bars indicate operation duration.

### 7.14 Skeleton Screens

**Skeleton Components**:
- Card Skeleton: Card shape with shimmer effect
- Text Skeleton: Lines with shimmer effect
- Avatar Skeleton: Circle with shimmer effect
- Image Skeleton: Rectangle with shimmer effect
- Table Skeleton: Table structure with cell placeholders

**Skeleton Animation**:
- Shimmer effect: Light gradient moving across element
- Pulse effect: Opacity pulsing
- Duration: 1.5 seconds
- Easing: Ease-in-out

**Rationale**: Skeleton screens maintain perceived performance by showing layout while content loads. Shimmer effect indicates loading state.

---

## 8. Responsive Design

### 8.1 Desktop (1280px and above)

**Layout**:
- Sidebar: Visible, 280px width
- Top Navigation: Visible
- Content Area: Full width minus sidebar
- Multi-column layouts for cards and tables

**Behavior**:
- Hover states enabled
- Tooltips on hover
- Rich interactions
- Full feature set available

**Screen Adaptations**:
- Tables: Full width with all columns
- Cards: 3-4 column grid
- Forms: Two-column layout where appropriate
- Modals: Medium or large size

---

### 8.2 Tablet (768px - 1279px)

**Layout**:
- Sidebar: Collapsible to icons-only (64px width) or hidden behind hamburger menu
- Top Navigation: Visible
- Content Area: Full width minus sidebar
- Two-column layouts for cards and tables

**Behavior**:
- Touch-optimized interactions
- Larger tap targets (44px minimum)
- Swipe gestures for navigation
- Simplified interactions

**Screen Adaptations**:
- Tables: Fewer columns, horizontal scroll for remaining
- Cards: 2-3 column grid
- Forms: Single column layout
- Modals: Medium size or full screen

---

### 8.3 Mobile (320px - 767px)

**Layout**:
- Sidebar: Hidden, replaced by bottom navigation bar
- Top Navigation: Simplified, hamburger menu for additional options
- Content Area: Full width
- Single column layouts

**Behavior**:
- Touch-first interactions
- Large tap targets (48px minimum)
- Swipe gestures for navigation and actions
- Simplified forms with stacked fields
- Bottom sheet for modals

**Screen Adaptations**:
- Tables: Card view instead of table
- Cards: Single column, stacked
- Forms: Single column, full-width inputs
- Modals: Full screen or bottom sheet
- Navigation: Bottom navigation bar with 5 main items

**Mobile-Specific Patterns**:
- Pull-to-refresh for lists
- Infinite scroll for long lists
- Swipe actions for list items
- FAB (Floating Action Button) for primary actions
- Bottom sheet for secondary actions

---

## 9. Accessibility

### 9.1 Keyboard Navigation

**Tab Order**: Logical tab order following visual layout

**Focus Indicators**: Visible focus ring (2px solid primary color)

**Keyboard Shortcuts**:
- Tab: Move focus forward
- Shift + Tab: Move focus backward
- Enter/Space: Activate focused element
- Escape: Close modals, dropdowns
- Arrow Keys: Navigate within lists, grids
- Home/End: Navigate to start/end of lists

**Skip Links**: "Skip to main content" link at top of page

**Rationale**: Keyboard navigation ensures users who cannot use mouse can navigate the application efficiently.

### 9.2 Focus States

**Focus Styles**:
- Outline: 2px solid primary color
- Offset: 2px offset to avoid clipping
- Background: Light primary color background (5% opacity)
- Transition: All 0.2s ease

**Focus Management**:
- Focus trap in modals
- Focus return on modal close
- Auto-focus on modal open
- Focus visible on page load

**Rationale**: Clear focus states ensure keyboard users know which element is currently focused.

### 9.3 Screen Reader Support

**ARIA Labels**:
- All interactive elements have aria-label or aria-labelledby
- Icons have aria-label for screen readers
- Status messages have aria-live regions
- Modals have aria-modal="true"
- Navigation has aria-label

**Semantic HTML**:
- Proper heading hierarchy (h1-h6)
- Lists for navigation and groups
- Buttons for actions, links for navigation
- Labels for form inputs
- Fieldset and legend for form groups

**Alt Text**:
- All images have descriptive alt text
- Decorative images have alt=""
- Icons have aria-hidden="true" if decorative

**Rationale**: Screen reader support ensures blind and visually impaired users can use the application.

### 9.4 Color Contrast

**Contrast Ratios**:
- Normal text: 4.5:1 minimum (WCAG AA)
- Large text (18px+): 3:1 minimum (WCAG AA)
- UI components: 3:1 minimum (WCAG AA)
- Focus indicators: 3:1 minimum (WCAG AA)

**Color Combinations**:
- Primary color on white: 4.8:1 (Pass)
- Primary color on primary light: 3.2:1 (Pass)
- Error color on white: 4.5:1 (Pass)
- Warning color on white: 3.1:1 (Pass)
- Gray text on white: 7:1 (Pass)

**Rationale**: Sufficient color contrast ensures text is readable for users with color vision deficiencies.

### 9.5 ARIA Labels

**Navigation**:
- Main navigation: aria-label="Main navigation"
- Breadcrumb: aria-label="Breadcrumb"
- Search: aria-label="Search"

**Forms**:
- Required fields: aria-required="true"
- Error messages: aria-describedby
- Success messages: aria-live="polite"

**Dynamic Content**:
- Loading states: aria-busy="true"
- Live regions: aria-live="polite" for notifications
- Alerts: aria-live="assertive" for critical alerts

**Modals**:
- Modal container: role="dialog", aria-modal="true"
- Modal title: aria-labelledby
- Close button: aria-label="Close modal"

**Rationale**: ARIA labels provide additional context for screen reader users, ensuring they understand the purpose and state of UI elements.

---

## 10. Deliverables

### 10.1 Complete UI Sitemap

```
Wildlife Population Intelligence System - UI Sitemap

Authentication
├── Login
├── Registration
└── Forgot Password

Main Application
├── Dashboard (Role-specific)
│   ├── Researcher Dashboard
│   ├── Conservation Officer Dashboard
│   ├── Forest Officer Dashboard
│   └── Admin Dashboard
├── Surveys
│   ├── Survey List
│   ├── Survey Details
│   └── Create/Edit Survey
├── Monitoring Sites
│   ├── Site List
│   ├── Site Details
│   └── Create/Edit Site
├── Devices
│   ├── Camera Traps
│   │   ├── Device List
│   │   ├── Device Details
│   │   └── Register/Edit Device
│   └── Audio Sensors
│       ├── Device List
│       ├── Device Details
│       └── Register/Edit Device
├── Observations
│   ├── Observation List
│   ├── Observation Details
│   └── Record/Edit Observation
├── Media
│   ├── Images
│   │   ├── Image Gallery
│   │   ├── Image Details
│   │   └── Upload Images
│   └── Audio
│       ├── Audio Library
│       ├── Audio Details
│       └── Upload Audio
├── Notifications
└── Settings
    ├── Profile
    ├── Account
    ├── Notifications
    ├── Display
    └── Privacy

Admin Only
├── User Management
│   ├── User List
│   ├── User Details
│   └── Invite/Edit User
└── Audit Logs
    ├── Log List
    └── Log Details
```

### 10.2 Screen Hierarchy

```
Level 1: Authentication Screens
├── Login
├── Registration
└── Forgot Password

Level 2: Dashboard
└── Dashboard (Role-specific)

Level 3: Main Navigation
├── Surveys
├── Monitoring Sites
├── Devices
├── Observations
├── Media
├── Notifications
└── Settings

Level 4: Detail Screens
├── Survey Details
├── Site Details
├── Device Details
├── Observation Details
├── Image Details
└── Audio Details

Level 5: Action Screens
├── Create/Edit Survey
├── Create/Edit Site
├── Register/Edit Device
├── Record/Edit Observation
├── Upload Images
└── Upload Audio

Level 6: Admin Screens
├── User Management
│   ├── User List
│   └── User Details
└── Audit Logs
    ├── Log List
    └── Log Details
```

### 10.3 Navigation Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        Navigation Flow                            │
└─────────────────────────────────────────────────────────────────┘

Login → Dashboard → [Select Module] → [List View] → [Detail View]
                                              ↓
                                      [Create/Edit Action]

Dashboard Quick Actions → Direct to Create Screens

Breadcrumb Navigation:
Dashboard → Surveys → Survey Details
Dashboard → Sites → Site Details → Devices → Device Details

Mobile Navigation:
Bottom Nav → [5 Main Items] → [Hamburger Menu] → [Additional Items]
```

### 10.4 Workflow Diagrams

**Survey Creation Workflow**:
```
Dashboard → Surveys → "Create Survey" → Survey Form → Save → 
Survey Details → "Add Site" → Site Form → Save → 
Site Details → "Add Device" → Device Form → Save → 
Site Details → "Add Observation" → Observation Form → Save → 
Dashboard
```

**Data Collection Workflow**:
```
Dashboard → Observations → "Record Observation" → Select Survey → 
Select Site → Choose Type → Upload Media → Fill Details → Save → 
Dashboard
```

**Device Registration Workflow**:
```
Dashboard → Camera Traps → "Register Device" → Select Site → 
Fill Device Details → Save → Device Details → "Upload Test Image" → 
Dashboard
```

### 10.5 Low-Fidelity Wireframe Descriptions

**Login Screen**:
- Centered card with logo at top
- Email and password fields stacked vertically
- "Sign in" button full width
- "Forgot password" link below button
- Social login buttons below divider
- "Sign up" link at bottom

**Dashboard (Researcher)**:
- Welcome header with user name
- 6 statistic cards in 2x3 grid
- Line chart for observations over time
- Pie chart for species distribution
- Recent observations table (5 rows)
- Quick action buttons (4 buttons)
- Recent activity feed (right sidebar)

**Survey List**:
- Page header with "Create Survey" button
- Search bar and filter dropdown
- Table with survey data
- Pagination controls at bottom
- Bulk action dropdown

**Observation Form**:
- Form header with "Record Observation" title
- Survey and Site dropdowns (required)
- Date and time picker
- Observation type radio buttons
- Species autocomplete
- Count number input
- Additional fields in accordion
- Save and Cancel buttons at bottom

**Image Upload**:
- Drag-and-drop upload area
- File selection button
- Progress indicators for each file
- Image preview grid
- Observation association form below
- Upload and Cancel buttons

### 10.6 Component Inventory

**Navigation Components**:
- Sidebar
- Top Navigation Bar
- Breadcrumb
- Bottom Navigation (Mobile)
- Hamburger Menu

**Layout Components**:
- Container
- Grid
- Card
- Section
- Divider

**Data Display Components**:
- Table
- List
- Card Grid
- Gallery
- Timeline
- Calendar

**Form Components**:
- Input
- Textarea
- Select
- Checkbox
- Radio Button
- Date Picker
- Time Picker
- DateTime Picker
- File Upload
- Map Picker
- Toggle Switch
- Slider

**Feedback Components**:
- Button
- Badge
- Alert
- Toast
- Modal
- Tooltip
- Progress Bar
- Spinner
- Skeleton

**Data Visualization Components**:
- Line Chart
- Bar Chart
- Pie Chart
- Donut Chart
- Map
- Heatmap
- Gauge

**Specialized Components**:
- Image Gallery
- Audio Player with Waveform
- Device Status Indicator
- Species Badge
- Location Map
- File Preview

### 10.7 Design System Specification

**Design Tokens**:
- Colors: 50+ color tokens
- Spacing: 7 spacing tokens
- Typography: 10 font size tokens, 4 font weight tokens
- Border Radius: 5 radius tokens
- Shadows: 4 shadow tokens
- Z-Index: 10 z-index tokens

**Component Library**:
- 30+ reusable components
- Consistent props interface
- Theme support (light/dark)
- Responsive variants

**Pattern Library**:
- Authentication patterns
- Data entry patterns
- Data display patterns
- Navigation patterns
- Feedback patterns
- Error handling patterns

### 10.8 UI Implementation Roadmap

**Phase 1: Foundation (Week 1)**
- Design system setup
- Base components (Button, Input, Card)
- Layout components
- Navigation components
- Authentication screens

**Phase 2: Core Features (Week 2)**
- Dashboard components
- Survey management screens
- Monitoring site screens
- Device management screens
- Table components

**Phase 3: Data Collection (Week 3)**
- Observation screens
- Image upload components
- Audio upload components
- Gallery components
- Form components

**Phase 4: Polish (Week 4)**
- Responsive design
- Accessibility improvements
- Performance optimization
- User testing iterations
- Documentation

---

**Document End**
