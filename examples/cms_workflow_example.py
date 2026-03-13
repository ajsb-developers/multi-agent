"""
CMS Workflow Example

This example demonstrates the complete CMS workflow with:
- Hasura GraphQL Engine + PostgreSQL
- Cloudflare R2 storage
- Admin dashboard with rich text editor
- Public pages showing API consumption
"""

import asyncio
import os
from dotenv import load_dotenv

# Add parent directory to path for imports
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.graph.state import AgentState
from src.graph.workflow import create_fullstack_workflow

# Load environment variables
load_dotenv()


async def main():
    """Run the CMS workflow."""

    print("=" * 80)
    print("CMS WORKFLOW - Generating Headless CMS with GraphQL")
    print("=" * 80)
    print()
    print("Configuration:")
    print("  - GraphQL: Hasura + PostgreSQL")
    print("  - Storage: Cloudflare R2")
    print("  - Editor: TipTap (Rich text)")
    print("  - Frontend: React + Vite + Apollo Client")
    print("  - Backend: Node.js functions")
    print("  - Public Pages: Included (example API consumption)")
    print()
    print("Estimated generation time: 22-27 minutes")
    print("Estimated output: ~177 files, ~35,000 lines of code")
    print()
    print("=" * 80)
    print()

    # Create workflow
    workflow = create_fullstack_workflow(
        output_dir="./output",
        write_files=True,
        backend_framework="node"  # Node.js for Hasura actions/functions
    )

    # Define the CMS task
    initial_state: AgentState = {
        "messages": [],
        "task": """Create a complete headless Content Management System (CMS) with GraphQL API.

## Core Requirements

### Technology Stack
- **GraphQL API**: Hasura GraphQL Engine + PostgreSQL
- **Storage**: Cloudflare R2 (S3-compatible) for media files
- **Backend**: Node.js functions for custom logic (media upload, scheduled publishing)
- **Frontend**: React + Vite + Apollo Client + TipTap (rich text editor)
- **Deployment**: Docker Compose for local development, Railway.app config for production

### Content Management Features

**Posts & Articles:**
- Title, slug (auto-generated from title), content (rich text HTML)
- Excerpt for previews
- Status: draft, review, scheduled, published, archived
- Scheduled publishing (publish_at timestamp)
- Featured image support
- SEO fields: meta_title, meta_description, meta_keywords
- Category (one per post)
- Tags (many-to-many)
- Author (user who created it)
- Timestamps: created_at, updated_at, published_at

**Pages:**
- Static pages with custom templates
- Title, slug, content, template (default, landing, about, contact)
- Status: draft, published
- SEO fields
- Author

**Categories:**
- Hierarchical categories (parent_id for nesting)
- Name, slug, description
- One-to-many with posts

**Tags:**
- Flat tag system
- Name, slug
- Many-to-many with posts

**Media Library:**
- Upload images, videos, documents to Cloudflare R2
- Store metadata in PostgreSQL: filename, mime_type, size_bytes, url, thumbnail_url
- Alt text, caption, description
- Folder organization
- Image processing: auto-generate thumbnails using Sharp

**Content Versioning:**
- Revisions table storing snapshots of posts
- JSONB column with full post content snapshot
- Can restore any previous revision

### User Roles & Permissions (Hasura)

**Roles:**
- Admin: Full access to everything
- Editor: Can create, edit, and publish all content
- Author: Can create and edit own content, can publish own content
- Contributor: Can create and edit own content, cannot publish
- Viewer: Read-only access to published content

**Hasura Permissions:**
- Admin: No filters, full access
- Editor: Can see and edit all content
- Author: Can only see own drafts, can see all published content
- Contributor: Can only see own drafts (cannot publish)
- Viewer (anonymous): Can only see published posts/pages

### Database Schema

**Core Tables:**
1. users (extends Hasura auth)
   - id, email, name, role, avatar_url, bio

2. posts
   - id, title, slug, content, excerpt, status
   - author_id, category_id, featured_image_id
   - meta_title, meta_description, meta_keywords
   - published_at, scheduled_at, created_at, updated_at

3. pages
   - id, title, slug, content, template, status
   - author_id, meta_title, meta_description
   - published_at, created_at, updated_at

4. categories
   - id, name, slug, description, parent_id

5. tags
   - id, name, slug

6. post_tags (junction table)
   - post_id, tag_id

7. media
   - id, filename, original_filename, mime_type, size_bytes
   - url, thumbnail_url
   - alt_text, caption, description, folder
   - uploaded_by, created_at

8. revisions
   - id, post_id, content_snapshot (JSONB), created_by, created_at

**Indexes:**
- posts(slug), posts(status), posts(author_id), posts(published_at)
- pages(slug)
- categories(slug), categories(parent_id)
- tags(slug)
- media(filename), media(mime_type)
- revisions(post_id)

### Backend Functions (Node.js + TypeScript)

**Hasura Actions:**
1. uploadMedia(file, userId) → Upload to Cloudflare R2, create thumbnail, return media record
2. generateSlug(title) → Create unique URL slug
3. createRevision(postId) → Save snapshot to revisions table

**Cron Job:**
- publishScheduledPosts() → Check for posts with scheduled_at <= NOW and status=scheduled, update to published

**Custom Logic:**
- Image processing with Sharp (resize, compress, thumbnails)
- Cloudflare R2 integration using AWS SDK (@aws-sdk/client-s3)
- Slug generation with slugify (ensure uniqueness)

### Frontend - Admin Dashboard

**Technology:**
- React 18 + Vite
- TypeScript
- Apollo Client (GraphQL)
- TipTap (rich text editor)
- Tailwind CSS
- React Router
- React Hook Form (forms)
- React Hot Toast (notifications)

**Admin Pages:**
1. Dashboard - Overview stats, recent posts, quick actions
2. Posts List - Table with filters (status, category, author), search, pagination, bulk actions
3. New/Edit Post - TipTap editor, sidebar with settings (status, category, tags, featured image, SEO)
4. Pages List - Similar to posts
5. New/Edit Page - Page editor with template selector
6. Media Library - Grid view, upload modal (drag-and-drop), metadata editor
7. Categories - Tree view, create/edit/delete
8. Tags - List view, create/edit/delete
9. Users - List users, manage roles
10. Settings - Site settings

**Key Components:**
- RichTextEditor (TipTap with formatting toolbar)
- MediaLibrary (grid view with upload)
- MediaPicker (select media in post editor)
- PostSettings sidebar (category, tags, featured image, SEO)
- RevisionHistory (view and restore revisions)
- SEOPanel (meta tags with Google preview)
- CategoryTree (hierarchical view)
- TagInput (autocomplete tag selector)
- StatusBadge (draft/review/published indicators)

**GraphQL Queries/Mutations:**
- Queries: getPosts, getPost, getPages, getMedia, getCategories, getTags
- Mutations: createPost, updatePost, deletePost, publishPost, uploadMedia
- Subscriptions: onPostCreated (real-time updates)

### Frontend - Public Pages (Example Implementation)

**Purpose:** Demonstrate how to consume the GraphQL API in your own web app

**Public Pages:**
1. Homepage (/) - Featured posts grid, hero section
2. Blog (/blog) - Post listing with pagination, filters
3. Single Post (/blog/:slug) - Full post with SEO meta tags, author info, related posts
4. Category (/category/:slug) - Posts by category
5. Tag (/tag/:slug) - Posts by tag
6. Page (/:slug) - Static page renderer
7. Search (/search?q=) - Search posts by title/content

**Features:**
- Apollo Client with anonymous role (public access)
- SEO with react-helmet-async
- Responsive design with Tailwind
- Loading states and error handling
- Pagination components
- Search functionality

**Example GraphQL Queries:**
```graphql
# Public can only see published content
query GetPublishedPosts {
  posts(
    where: { status: { _eq: "published" } }
    order_by: { published_at: desc }
  ) {
    id
    title
    slug
    excerpt
    published_at
    featured_image { url, alt_text }
    author { name, avatar_url }
    category { name, slug }
    tags { tag { name, slug } }
  }
}
```

### Deployment Setup

**Docker Compose (Local Development):**
```yaml
services:
  postgres:
    image: postgres:15
    volumes:
      - db_data:/var/lib/postgresql/data
    environment:
      POSTGRES_PASSWORD: postgres

  hasura:
    image: hasura/graphql-engine:latest
    ports:
      - "8080:8080"
    environment:
      HASURA_GRAPHQL_DATABASE_URL: postgres://postgres:postgres@postgres:5432/postgres
      HASURA_GRAPHQL_ENABLE_CONSOLE: "true"
      HASURA_GRAPHQL_ADMIN_SECRET: admin_secret_key
      HASURA_GRAPHQL_UNAUTHORIZED_ROLE: anonymous
```

**Railway.app Config:**
- Dockerfile for Hasura
- PostgreSQL plugin
- Environment variables
- Auto-deploy on git push

**Environment Variables:**
```
# Hasura
HASURA_GRAPHQL_DATABASE_URL=postgresql://...
HASURA_GRAPHQL_ADMIN_SECRET=your-admin-secret

# Cloudflare R2
R2_ACCOUNT_ID=your-account-id
R2_ACCESS_KEY_ID=your-access-key
R2_SECRET_ACCESS_KEY=your-secret-key
R2_BUCKET_NAME=cms-media

# Frontend
VITE_HASURA_ENDPOINT=http://localhost:8080/v1/graphql
VITE_HASURA_WS_ENDPOINT=ws://localhost:8080/v1/graphql
```

### Additional Features

**Publishing Workflow:**
- Draft → Review → Scheduled → Published → Archived
- Schedule posts for future publishing
- Preview unpublished content

**SEO:**
- Meta titles, descriptions, keywords
- Open Graph tags for social sharing
- Google search preview
- Auto-generate meta description from excerpt

**Media Processing:**
- Auto-resize images
- Generate thumbnails (300x300)
- Optimize file sizes
- Support: JPG, PNG, GIF, WebP

**Search:**
- Search posts by title, content, excerpt
- Filter by category, tag, status
- Full-text search using PostgreSQL ILIKE

### Documentation

Generate comprehensive documentation:
1. DATABASE.md - Schema, tables, relationships, permissions
2. HASURA_SETUP.md - How to set up Hasura locally and deploy
3. API.md - GraphQL schema, queries, mutations, examples
4. DEPLOYMENT.md - Docker, Railway, DigitalOcean, AWS instructions
5. DEVELOPMENT.md - Local development setup
6. README.md - Overview, quick start, features

### File Organization

**Database (cms-database/):**
- migrations/ (SQL files)
- hasura/metadata/ (YAML configs)
- docker-compose.yml
- railway.json
- types/graphql.ts (generated types)

**Backend (cms-backend/):**
- functions/ (Node.js functions)
- lib/ (hasura client, R2 client, image processing)
- tests/
- package.json

**Frontend (cms-frontend/):**
- src/
  - components/ (admin + public)
  - pages/ (admin + public)
  - graphql/ (queries, mutations, subscriptions)
  - hooks/
  - contexts/
  - lib/ (apollo client)
- public/
- package.json
- vite.config.ts
- tailwind.config.js

## Implementation Notes

1. Use Hasura for auto-generated GraphQL CRUD operations
2. Custom business logic in Node.js functions (media upload, scheduled publishing)
3. TipTap for rich text editing (not Markdown)
4. Cloudflare R2 using AWS SDK (S3-compatible)
5. Role-based permissions enforced in Hasura
6. Real-time updates via GraphQL subscriptions
7. Public pages use anonymous role (read-only published content)
8. Admin uses authenticated roles (author, editor, admin)

## Success Criteria

- Complete headless CMS with GraphQL API
- Admin dashboard with all content management features
- Public example pages showing API consumption
- Media upload with Cloudflare R2
- Rich text editor (TipTap)
- Publishing workflow with scheduling
- Revision history
- SEO optimization
- User roles and permissions
- Docker Compose for local development
- Railway deployment config
- Comprehensive documentation
- ~177 files, ~35,000 lines of code
""",
        "research_data": "",
        "database_schema": "",
        "backend_code": "",
        "frontend_code": "",
        "output_path": "",
        "database_output_path": "",
        "backend_output_path": "",
        "project_name": "cms",
        "next_agent": "researcher",
    }

    print("Starting workflow execution...")
    print()

    # Run the workflow
    try:
        result = await workflow.ainvoke(initial_state)

        print()
        print("=" * 80)
        print("WORKFLOW COMPLETED SUCCESSFULLY!")
        print("=" * 80)
        print()
        print("Generated Files:")
        print(f"  Database: {result.get('database_output_path', 'N/A')}")
        print(f"  Backend:  {result.get('backend_output_path', 'N/A')}")
        print(f"  Frontend: {result.get('output_path', 'N/A')}")
        print()
        print("Next Steps:")
        print("  1. Install Docker Desktop if not already installed")
        print("  2. Navigate to database directory:")
        print(f"     cd {result.get('database_output_path', './output/cms-database')}")
        print("  3. Start Hasura + PostgreSQL:")
        print("     docker-compose up -d")
        print("  4. Access Hasura Console:")
        print("     http://localhost:8080/console")
        print("  5. Run migrations (if needed):")
        print("     hasura migrate apply")
        print("  6. Navigate to frontend directory:")
        print(f"     cd {result.get('output_path', './output/cms-frontend')}")
        print("  7. Install dependencies:")
        print("     npm install")
        print("  8. Start development server:")
        print("     npm run dev")
        print("  9. Open in browser:")
        print("     http://localhost:5173")
        print()
        print("Check the README.md files in each directory for detailed instructions.")
        print()
        print("=" * 80)

    except Exception as e:
        print()
        print("=" * 80)
        print("ERROR: Workflow failed")
        print("=" * 80)
        print(f"Error: {str(e)}")
        print()
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
