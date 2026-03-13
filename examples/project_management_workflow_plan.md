# Project Management App - Full-Stack Workflow Plan

## Overview

This plan outlines what the multi-agent workflow would generate for a complete project management application.

## Application Scope

### Core Features
- **Projects**: Create and manage multiple projects
- **Tasks/Issues**: Create, assign, and track tasks within projects
- **Team Management**: Invite team members, assign roles (admin, member, viewer)
- **Task Assignments**: Assign tasks to team members
- **Status Tracking**: Todo, In Progress, Done, Blocked
- **Priority Levels**: Low, Medium, High, Critical
- **Comments & Discussions**: Thread-based comments on tasks
- **Activity Log**: Track all changes and updates
- **Dashboard**: Overview with statistics and recent activity
- **Due Dates & Milestones**: Track deadlines

### Agile/Scrum Features
- **Sprints**: Time-boxed iterations with start/end dates and goals
- **Backlog Management**: Product backlog separate from active sprint
- **Story Points**: Estimation and velocity tracking
- **Task Hierarchy**: Epic → Story → Task → Subtask relationships
- **Burndown Charts**: Visual progress tracking within sprints
- **Velocity Tracking**: Historical sprint completion metrics
- **Sprint Planning**: Move items from backlog to sprint
- **Sprint Board**: Active sprint kanban board
- **Task Types**: Epic, Story, Task, Bug with different icons/colors

### User Roles
- **Admin**: Full control (create/delete projects, manage team)
- **Member**: Can create/edit tasks, comment
- **Viewer**: Read-only access

---

## Workflow Execution Plan

### 1. Researcher Agent Output

**What it would analyze:**
- Multi-tenant architecture (workspaces/organizations)
- Complex permission system (project-level + task-level)
- Relational data model (projects → tasks → comments)
- Real-time updates (for collaboration)

**Architecture Recommendations:**

#### System Architecture
```
Pattern: Monolith with clear domain boundaries
Rationale:
  - Single team development
  - Moderate complexity
  - Clear domain separation (auth, projects, tasks, comments)
  - Easier to maintain than microservices for this scale
```

#### Tech Stack
```
Database: Supabase (PostgreSQL)
  Why: RLS for multi-tenant security, built-in auth, real-time subscriptions

Backend: Express + TypeScript
  Why: Fast development, type safety, good for REST APIs

Frontend: React + Vite + Tailwind CSS
  Why: Component reusability, fast dev server, modern UI
```

#### Key Architectural Decisions

**1. Multi-Tenancy Model**
```
Decision: Organization-based multi-tenancy
Structure:
  - Each user can belong to multiple organizations
  - Each project belongs to one organization
  - RLS policies enforce data isolation
```

**2. Permission System**
```
Decision: Role-Based Access Control (RBAC)
Levels:
  - Organization level: owner, admin, member
  - Project level: admin, member, viewer
Implementation: Check permissions in backend + enforce in RLS
```

**3. Data Model**
```
Decision: Normalized relational model
Tables:
  - organizations
  - organization_members (join table)
  - projects
  - project_members (join table)
  - tasks
  - task_assignments (join table)
  - comments
  - activity_logs
```

**4. Real-time Updates**
```
Decision: Use Supabase Realtime for task updates
Scope: Project members see live task status changes
Implementation: Frontend subscribes to project-specific channels
```

---

### 2. Database Agent Output

**What it would generate:**

#### Database Schema (18-22 files)

**Files:**
```
supabase/
├── migrations/
│   ├── 001_create_organizations.sql
│   ├── 002_create_projects.sql
│   ├── 003_create_tasks.sql
│   ├── 004_create_comments.sql
│   ├── 005_create_activity_logs.sql
│   └── 006_create_rls_policies.sql
├── seed.sql
└── types/
    └── database.ts

docs/
├── DATABASE.md
└── SETUP.md

.env.example
README.md
```

#### Key Tables

**organizations**
```sql
CREATE TABLE organizations (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name TEXT NOT NULL,
  slug TEXT UNIQUE NOT NULL,
  owner_id UUID REFERENCES auth.users(id) NOT NULL,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

**projects**
```sql
CREATE TABLE projects (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  organization_id UUID REFERENCES organizations(id) ON DELETE CASCADE,
  name TEXT NOT NULL,
  description TEXT,
  status TEXT DEFAULT 'active', -- active, archived
  created_by UUID REFERENCES auth.users(id),
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

**sprints**
```sql
CREATE TABLE sprints (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  project_id UUID REFERENCES projects(id) ON DELETE CASCADE,
  name TEXT NOT NULL,
  goal TEXT,
  start_date TIMESTAMPTZ NOT NULL,
  end_date TIMESTAMPTZ NOT NULL,
  status TEXT DEFAULT 'planned', -- planned, active, completed
  created_by UUID REFERENCES auth.users(id),
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

**tasks**
```sql
CREATE TABLE tasks (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  project_id UUID REFERENCES projects(id) ON DELETE CASCADE,
  sprint_id UUID REFERENCES sprints(id) ON DELETE SET NULL,
  parent_task_id UUID REFERENCES tasks(id) ON DELETE CASCADE, -- For hierarchy
  title TEXT NOT NULL,
  description TEXT,
  task_type TEXT DEFAULT 'task', -- epic, story, task, bug
  status TEXT DEFAULT 'todo', -- todo, in_progress, done, blocked
  priority TEXT DEFAULT 'medium', -- low, medium, high, critical
  story_points INTEGER, -- Estimation (1, 2, 3, 5, 8, 13, 21)
  created_by UUID REFERENCES auth.users(id),
  due_date TIMESTAMPTZ,
  completed_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Index for hierarchy queries
CREATE INDEX idx_tasks_parent ON tasks(parent_task_id);
CREATE INDEX idx_tasks_sprint ON tasks(sprint_id);
```

**project_members**
```sql
CREATE TABLE project_members (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  project_id UUID REFERENCES projects(id) ON DELETE CASCADE,
  user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
  role TEXT DEFAULT 'member', -- admin, member, viewer
  created_at TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(project_id, user_id)
);
```

**task_assignments**
```sql
CREATE TABLE task_assignments (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  task_id UUID REFERENCES tasks(id) ON DELETE CASCADE,
  user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
  assigned_by UUID REFERENCES auth.users(id),
  created_at TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(task_id, user_id)
);
```

**comments**
```sql
CREATE TABLE comments (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  task_id UUID REFERENCES tasks(id) ON DELETE CASCADE,
  user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
  content TEXT NOT NULL,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

**activity_logs**
```sql
CREATE TABLE activity_logs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  organization_id UUID REFERENCES organizations(id) ON DELETE CASCADE,
  project_id UUID REFERENCES projects(id) ON DELETE CASCADE,
  task_id UUID REFERENCES tasks(id) ON DELETE SET NULL,
  user_id UUID REFERENCES auth.users(id),
  action TEXT NOT NULL, -- created, updated, deleted, assigned, commented
  entity_type TEXT NOT NULL, -- project, task, comment
  entity_id UUID,
  metadata JSONB,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
```

#### RLS Policies

**Organizations**
```sql
-- Users can view organizations they're members of
CREATE POLICY "Users can view their organizations"
  ON organizations FOR SELECT
  USING (
    id IN (
      SELECT organization_id FROM organization_members
      WHERE user_id = auth.uid()
    )
  );
```

**Projects**
```sql
-- Users can view projects in their organizations
CREATE POLICY "Users can view organization projects"
  ON projects FOR SELECT
  USING (
    organization_id IN (
      SELECT organization_id FROM organization_members
      WHERE user_id = auth.uid()
    )
  );
```

**Tasks**
```sql
-- Users can view tasks in projects they have access to
CREATE POLICY "Users can view project tasks"
  ON tasks FOR SELECT
  USING (
    project_id IN (
      SELECT project_id FROM project_members
      WHERE user_id = auth.uid()
    )
  );

-- Members can create tasks
CREATE POLICY "Members can create tasks"
  ON tasks FOR INSERT
  WITH CHECK (
    project_id IN (
      SELECT project_id FROM project_members
      WHERE user_id = auth.uid() AND role IN ('admin', 'member')
    )
  );
```

---

### 3. Backend Agent Output

**What it would generate:**

#### Backend API (50-60 files)

**Project Structure:**
```
src/
├── routes/
│   ├── index.ts
│   ├── organizations.ts
│   ├── projects.ts
│   ├── sprints.ts               # NEW: Sprint management
│   ├── tasks.ts
│   ├── comments.ts
│   ├── members.ts
│   └── activity.ts
├── controllers/
│   ├── organizationController.ts
│   ├── projectController.ts
│   ├── sprintController.ts      # NEW
│   ├── taskController.ts
│   ├── commentController.ts
│   └── memberController.ts
├── services/
│   ├── supabase.ts
│   ├── organizationService.ts
│   ├── projectService.ts
│   ├── sprintService.ts         # NEW
│   ├── taskService.ts
│   ├── commentService.ts
│   ├── memberService.ts
│   ├── metricsService.ts        # NEW: Burndown, velocity calculations
│   └── activityService.ts
├── middleware/
│   ├── auth.ts
│   ├── permissions.ts           # NEW: Check user roles
│   ├── validate.ts
│   └── errorHandler.ts
├── types/
│   ├── index.ts
│   ├── organization.ts
│   ├── project.ts
│   ├── task.ts
│   └── permissions.ts
├── utils/
│   ├── errors.ts
│   ├── logger.ts
│   └── permissions.ts           # NEW: Permission checking logic
└── schemas/
    ├── organization.schema.ts
    ├── project.schema.ts
    ├── task.schema.ts
    └── comment.schema.ts

tests/
├── organizations.test.ts
├── projects.test.ts
├── tasks.test.ts
└── permissions.test.ts

package.json
tsconfig.json
.env.example
README.md
```

#### Key API Endpoints

**Organizations**
```typescript
POST   /api/v1/organizations              - Create organization
GET    /api/v1/organizations              - List user's organizations
GET    /api/v1/organizations/:id          - Get organization details
PUT    /api/v1/organizations/:id          - Update organization
DELETE /api/v1/organizations/:id          - Delete organization
POST   /api/v1/organizations/:id/members  - Invite member
DELETE /api/v1/organizations/:id/members/:userId - Remove member
```

**Projects**
```typescript
POST   /api/v1/projects                   - Create project
GET    /api/v1/projects                   - List projects (filtered by org)
GET    /api/v1/projects/:id               - Get project details
PUT    /api/v1/projects/:id               - Update project
DELETE /api/v1/projects/:id               - Delete project
POST   /api/v1/projects/:id/members       - Add project member
PUT    /api/v1/projects/:id/members/:userId - Update member role
DELETE /api/v1/projects/:id/members/:userId - Remove member
GET    /api/v1/projects/:id/activity      - Get project activity log
```

**Sprints**
```typescript
POST   /api/v1/sprints                    - Create sprint
GET    /api/v1/sprints                    - List sprints (filtered by project)
GET    /api/v1/sprints/:id                - Get sprint details
PUT    /api/v1/sprints/:id                - Update sprint
DELETE /api/v1/sprints/:id                - Delete sprint
PATCH  /api/v1/sprints/:id/start          - Start sprint (set status=active)
PATCH  /api/v1/sprints/:id/complete       - Complete sprint (set status=completed)
GET    /api/v1/sprints/:id/burndown       - Get burndown chart data
GET    /api/v1/sprints/:id/velocity       - Get velocity metrics
POST   /api/v1/sprints/:id/tasks          - Add task to sprint
DELETE /api/v1/sprints/:id/tasks/:taskId  - Remove task from sprint
```

**Tasks**
```typescript
POST   /api/v1/tasks                      - Create task
GET    /api/v1/tasks                      - List tasks (filtered by project/sprint/type)
GET    /api/v1/tasks/:id                  - Get task details
GET    /api/v1/tasks/:id/subtasks         - Get child tasks (hierarchy)
PUT    /api/v1/tasks/:id                  - Update task
DELETE /api/v1/tasks/:id                  - Delete task
POST   /api/v1/tasks/:id/assign           - Assign task to user
DELETE /api/v1/tasks/:id/assign/:userId   - Unassign task
PATCH  /api/v1/tasks/:id/status           - Update task status
PATCH  /api/v1/tasks/:id/points           - Update story points
PATCH  /api/v1/tasks/:id/sprint           - Move task to different sprint
GET    /api/v1/projects/:id/backlog       - Get backlog (tasks not in sprint)
```

**Comments**
```typescript
POST   /api/v1/tasks/:taskId/comments     - Add comment
GET    /api/v1/tasks/:taskId/comments     - List comments
PUT    /api/v1/comments/:id               - Update comment
DELETE /api/v1/comments/:id               - Delete comment
```

#### Permission Middleware Example

```typescript
// middleware/permissions.ts
export const requireProjectRole = (allowedRoles: ProjectRole[]) => {
  return async (req: Request, res: Response, next: NextFunction) => {
    const userId = req.user!.id;
    const projectId = req.params.projectId || req.body.project_id;

    const { data: member } = await supabase
      .from('project_members')
      .select('role')
      .eq('project_id', projectId)
      .eq('user_id', userId)
      .single();

    if (!member || !allowedRoles.includes(member.role)) {
      throw new ForbiddenError('Insufficient permissions');
    }

    req.projectRole = member.role;
    next();
  };
};

// Usage in routes:
router.delete(
  '/projects/:id',
  authenticate,
  requireProjectRole(['admin']),  // Only admins can delete projects
  deleteProject
);
```

---

### 4. Frontend Agent Output

**What it would generate:**

#### Frontend App (100-120 files)

**Project Structure:**
```
src/
├── components/
│   ├── ui/                      # Reusable UI components
│   │   ├── Button.jsx
│   │   ├── Input.jsx
│   │   ├── Modal.jsx
│   │   ├── Dropdown.jsx
│   │   ├── Card.jsx
│   │   ├── Badge.jsx
│   │   ├── Avatar.jsx
│   │   └── ...
│   ├── auth/
│   │   ├── ProtectedRoute.jsx
│   │   └── RoleGuard.jsx       # NEW: Role-based access
│   ├── layout/
│   │   ├── Header.jsx
│   │   ├── Sidebar.jsx          # NEW: Navigation sidebar
│   │   ├── MainLayout.jsx
│   │   └── AuthLayout.jsx
│   ├── organizations/
│   │   ├── OrganizationList.jsx
│   │   ├── OrganizationCard.jsx
│   │   ├── CreateOrganizationModal.jsx
│   │   └── OrganizationSettings.jsx
│   ├── projects/
│   │   ├── ProjectList.jsx
│   │   ├── ProjectCard.jsx
│   │   ├── ProjectDetail.jsx
│   │   ├── CreateProjectModal.jsx
│   │   ├── ProjectSettings.jsx
│   │   └── ProjectMembers.jsx
│   ├── sprints/
│   │   ├── SprintList.jsx       # NEW: List all sprints
│   │   ├── SprintCard.jsx       # NEW: Sprint summary card
│   │   ├── SprintBoard.jsx      # NEW: Active sprint kanban board
│   │   ├── SprintDetail.jsx     # NEW: Sprint details page
│   │   ├── CreateSprintModal.jsx # NEW
│   │   ├── SprintPlanning.jsx   # NEW: Move tasks from backlog to sprint
│   │   ├── BurndownChart.jsx    # NEW: Sprint burndown visualization
│   │   └── VelocityChart.jsx    # NEW: Historical velocity
│   ├── tasks/
│   │   ├── TaskList.jsx
│   │   ├── TaskBoard.jsx        # Kanban board view
│   │   ├── TaskCard.jsx
│   │   ├── TaskDetail.jsx
│   │   ├── CreateTaskModal.jsx
│   │   ├── TaskFilters.jsx
│   │   ├── TaskAssignee.jsx     # Assignment UI
│   │   ├── TaskHierarchy.jsx    # NEW: Epic/Story/Task tree view
│   │   ├── TaskTypeIcon.jsx     # NEW: Icon for epic/story/task/bug
│   │   ├── StoryPointPicker.jsx # NEW: Fibonacci point selector
│   │   └── BacklogView.jsx      # NEW: Product backlog
│   ├── comments/
│   │   ├── CommentList.jsx      # NEW: Comment thread
│   │   ├── CommentItem.jsx
│   │   └── CommentForm.jsx
│   ├── dashboard/
│   │   ├── DashboardStats.jsx   # NEW: Overview stats
│   │   ├── RecentActivity.jsx   # NEW: Activity feed
│   │   ├── MyTasks.jsx
│   │   └── ProjectOverview.jsx
│   └── members/
│       ├── MemberList.jsx       # NEW: Team management
│       ├── InviteMemberModal.jsx
│       └── MemberCard.jsx
├── pages/
│   ├── auth/
│   │   ├── LoginPage.jsx
│   │   └── SignupPage.jsx
│   ├── dashboard/
│   │   └── DashboardPage.jsx    # NEW: Main dashboard
│   ├── organizations/
│   │   ├── OrganizationsPage.jsx
│   │   └── OrganizationDetailPage.jsx
│   ├── projects/
│   │   ├── ProjectsPage.jsx
│   │   ├── ProjectDetailPage.jsx
│   │   └── BacklogPage.jsx      # NEW: Product backlog management
│   ├── sprints/
│   │   ├── SprintsPage.jsx      # NEW: List all sprints
│   │   ├── SprintDetailPage.jsx # NEW: Sprint board + burndown
│   │   └── SprintPlanningPage.jsx # NEW: Sprint planning view
│   ├── tasks/
│   │   └── TaskDetailPage.jsx
│   └── profile/
│       └── ProfilePage.jsx
├── hooks/
│   ├── useAuth.js
│   ├── useOrganizations.js
│   ├── useProjects.js
│   ├── useSprints.js            # NEW: Sprint CRUD operations
│   ├── useTasks.js
│   ├── useComments.js
│   ├── usePermissions.js        # Check user permissions
│   ├── useRealtime.js           # Realtime subscriptions
│   ├── useSprintMetrics.js      # NEW: Burndown, velocity data
│   └── useTaskHierarchy.js      # NEW: Parent/child task relationships
├── contexts/
│   ├── AuthContext.jsx
│   └── OrganizationContext.jsx  # NEW: Current org context
├── lib/
│   ├── supabase.js
│   ├── api.js
│   └── permissions.js           # NEW: Permission helpers
├── utils/
│   ├── formatters.js
│   └── validators.js
└── styles/
    └── index.css

public/
├── favicon.svg
└── ...

index.html
package.json
vite.config.js
tailwind.config.js
.env.example
README.md
```

#### Key UI Features

**Dashboard Page**
```jsx
// Shows:
// - Welcome message
// - Quick stats (total projects, tasks assigned, tasks completed)
// - Recent activity feed
// - My tasks (assigned to current user)
// - Quick access to organizations/projects
```

**Kanban Board**
```jsx
// Task board with columns:
// - Todo
// - In Progress
// - Done
// - Blocked
//
// Features:
// - Drag and drop to change status
// - Filter by assignee
// - Filter by priority
// - Color-coded priority badges
```

**Project Detail Page**
```jsx
// Shows:
// - Project info header
// - Task board/list toggle
// - Team members sidebar
// - Activity log
// - Project settings (for admins)
```

**Permission Guards**
```jsx
// Only show UI elements based on user role
<RoleGuard roles={['admin', 'member']}>
  <Button onClick={createTask}>New Task</Button>
</RoleGuard>

<RoleGuard roles={['admin']}>
  <Button onClick={deleteProject}>Delete Project</Button>
</RoleGuard>
```

**Real-time Updates**
```jsx
// Subscribe to task updates in current project
useEffect(() => {
  const channel = supabase
    .channel(`project:${projectId}`)
    .on('postgres_changes', {
      event: '*',
      schema: 'public',
      table: 'tasks',
      filter: `project_id=eq.${projectId}`
    }, (payload) => {
      // Update local task list when tasks change
      handleTaskUpdate(payload);
    })
    .subscribe();

  return () => channel.unsubscribe();
}, [projectId]);
```

#### Agile-Specific UI Features

**Sprint Planning View**
```jsx
// Shows:
// - Backlog (left): All tasks not in a sprint
// - Sprint (right): Tasks in the selected sprint
// - Drag and drop to add tasks to sprint
// - Total story points counter
// - Team velocity indicator
// - Sprint capacity warning if overallocated
```

**Sprint Board**
```jsx
// Active sprint kanban board with:
// - Columns: Todo, In Progress, Done
// - Task cards showing: title, type icon, story points, assignee
// - Filter by: task type, assignee, epic
// - Sprint progress bar (completed points / total points)
// - Days remaining in sprint
```

**Burndown Chart**
```jsx
// Line chart showing:
// - X-axis: Days in sprint
// - Y-axis: Story points remaining
// - Ideal burndown line (linear)
// - Actual burndown line (updated daily)
// - Current progress indicator
// - Completion projection
```

**Backlog View**
```jsx
// Product backlog management:
// - List view with grouping by epic
// - Drag to reorder priority
// - Filter by: type (epic/story/task/bug), unestimated
// - Quick estimate (story points picker)
// - Create epic hierarchy (epic → stories → tasks)
// - "Ready for sprint" indicator (has story points, acceptance criteria)
```

**Task Type Indicators**
```jsx
// Visual distinction for different task types:
// - Epic: Large diamond icon, purple color
// - Story: Document icon, blue color
// - Task: Checkmark icon, green color
// - Bug: Bug icon, red color
```

**Story Point Picker**
```jsx
// Fibonacci sequence selector:
// - Options: 1, 2, 3, 5, 8, 13, 21
// - Visual size representation
// - Quick inline editing on task cards
// - Bulk estimation mode for backlog refinement
```

**Velocity Chart**
```jsx
// Bar chart showing historical sprint performance:
// - X-axis: Sprint names
// - Y-axis: Story points completed
// - Average velocity line
// - Planned vs completed comparison
// - Trend indicator (improving/declining)
```

---

## Comparison: Task Manager vs Project Manager (Basic) vs Project Manager (Agile)

| Feature | Task Manager | Project Manager (Basic) | Project Manager (Agile) |
|---------|-------------|------------------------|------------------------|
| **Complexity** | Simple | Medium | High |
| **Tables** | 2-3 tables | 8-10 tables | 9-11 tables |
| **Multi-tenancy** | No | Yes (organizations) | Yes (organizations) |
| **Permissions** | User-level only | Multi-level (org + project) | Multi-level (org + project) |
| **Team Management** | No | Yes | Yes |
| **Sprints** | No | No | Yes |
| **Story Points** | No | No | Yes |
| **Burndown Charts** | No | No | Yes |
| **Task Hierarchy** | No | No | Yes (Epic → Story → Task) |
| **Backlog Management** | No | No | Yes |
| **Real-time** | Optional | Recommended | Recommended |
| **Backend Files** | ~20 files | ~45 files | ~55 files |
| **Frontend Files** | ~40 files | ~90 files | ~115 files |
| **Total Files** | ~75 files | ~150 files | ~185 files |
| **Lines of Code** | ~8,000 | ~22,000 | ~28,000 |
| **Development Time** | 1-2 weeks | 3-4 weeks | 4-6 weeks |

---

## Estimated Output

### File Count (With Agile Features)
- **Database**: ~20 files (migrations, types, docs)
- **Backend**: ~55 files (routes, controllers, services, middleware, metrics, tests)
- **Frontend**: ~115 files (components, pages, hooks, contexts, charts)
- **Total**: ~185 files

### Lines of Code (Approximate)
- **Database**: ~2,500 lines (SQL + TypeScript types + sprint tables)
- **Backend**: ~10,000 lines (TypeScript + sprint/metrics logic)
- **Frontend**: ~15,500 lines (JSX/TypeScript + agile UI components)
- **Total**: ~28,000 lines

### Key Agile Additions
- **Sprint Management**: Full CRUD + start/complete actions
- **Burndown Charts**: Daily tracking visualization
- **Velocity Tracking**: Historical sprint performance
- **Backlog Management**: Separate product backlog view
- **Story Points**: Fibonacci estimation system
- **Task Hierarchy**: Epic → Story → Task → Subtask
- **Sprint Planning**: Drag-and-drop interface
- **Metrics Service**: Calculations for burndown, velocity

---

## Next Steps (If Approved)

1. Create `project_management_workflow_example.py`
2. Define the task with all features and requirements
3. Run the workflow: `python examples/project_management_workflow_example.py`
4. Output will be generated in: `output/project-manager-{database,backend,frontend}`

---

## Questions to Consider

Before running the workflow, consider adding:

1. **Real-time Updates**: Live updates when tasks change (recommended for agile)
2. **File Attachments**: Task file uploads
3. **Time Tracking**: Time spent logging
4. **Notifications**: Email/push notifications for assignments
5. **Search**: Full-text search across projects/tasks
6. **Tags/Labels**: Custom task categorization
7. **Templates**: Project/task templates for reuse
8. **Custom Fields**: Additional task metadata

**Included by default (Agile features):**
- ✅ Sprints with start/end dates
- ✅ Story points estimation
- ✅ Burndown charts
- ✅ Velocity tracking
- ✅ Task hierarchy (Epic → Story → Task → Bug)
- ✅ Backlog management
- ✅ Sprint planning interface

Any additional features can be added to the initial task description.

---

## Advantages of This Approach

1. **Complete System**: All three layers (DB, API, UI) in one workflow
2. **Agile-Ready**: Full scrum/kanban support out of the box
3. **Consistent**: Researcher ensures architectural consistency across layers
4. **Production-Ready**: Includes auth, permissions, validation, error handling
5. **Well-Structured**: Follows best practices for each technology
6. **Fast**: Generate ~185 files in 20-25 minutes
7. **Customizable**: Each agent uses markdown configs for easy tweaking
8. **Metrics-Driven**: Built-in burndown, velocity tracking for agile teams

---

## Ready to Execute?

Once you approve this plan, I can:
1. Create the workflow example file
2. Run the complete workflow
3. Generate all ~185 files with full agile features
4. Provide setup instructions

**What you'll get:**
- Complete agile project management system
- Sprint planning and tracking
- Burndown and velocity charts
- Task hierarchy (epics, stories, tasks, bugs)
- Story point estimation
- Product backlog management
- Multi-tenant with RBAC
- Real-time collaboration features

Let me know if you want to:
- Modify any features
- Add/remove functionality
- Change the tech stack
- **Proceed with generation** ✅
