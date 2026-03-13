# Content Management System - Full-Stack Workflow Plan (GraphQL)

## Overview

This plan outlines what the multi-agent workflow would generate for a complete Content Management System using GraphQL.

## Application Scope

### Core Features

**Content Management**
- **Posts/Articles**: Create, edit, publish blog posts and articles
- **Pages**: Static pages with custom layouts and templates
- **Media Library**: Upload, organize, and manage images, videos, files
- **Categories & Tags**: Organize content with hierarchical categories and tags
- **Custom Fields**: Flexible metadata for different content types

**Publishing Workflow**
- **Status Management**: Draft → Review → Published → Archived
- **Scheduling**: Publish content at specific date/time
- **Revisions**: Version history with rollback capability
- **Preview**: Preview unpublished content before going live

**User Management**
- **Roles**: Admin, Editor, Author, Contributor, Viewer
- **Permissions**: Granular control over who can create/edit/publish/delete
- **Multi-author**: Multiple users collaborating on content

**Content Features**
- **Rich Text Editor**: WYSIWYG editor with formatting, embeds, code blocks
- **SEO**: Meta titles, descriptions, keywords, Open Graph tags
- **Slugs**: URL-friendly slugs with auto-generation
- **Featured Images**: Thumbnail/hero images for posts
- **Excerpts**: Short summaries for listings

**Media Management**
- **Upload**: Drag-and-drop file uploads
- **Organization**: Folders/collections for media
- **Metadata**: Alt text, captions, descriptions
- **Image Processing**: Auto-resize, thumbnails, optimization
- **Search**: Search media by filename, tags

### User Roles & Permissions

- **Admin**: Full system access, manage users, settings
- **Editor**: Create, edit, publish all content
- **Author**: Create and edit own content, publish own content
- **Contributor**: Create and edit own content, cannot publish
- **Viewer**: Read-only access

---

## Technology Stack Decision

### GraphQL Database: **Hasura + PostgreSQL**

**Why Hasura:**
- ✅ Instant GraphQL API from PostgreSQL schema
- ✅ Built-in authorization (role-based permissions like RLS)
- ✅ Real-time subscriptions out of the box
- ✅ No need to write resolvers for basic CRUD
- ✅ Excellent developer experience
- ✅ Can add custom business logic via Actions/Events

**Alternative Considered:**
- Apollo Server + PostgreSQL: More control but requires writing all resolvers
- Hasura is faster for this use case

---

## Workflow Execution Plan

### 1. Researcher Agent Output

**What it would analyze:**

#### System Architecture
```
Pattern: Headless CMS Architecture
Rationale:
  - Decoupled frontend and backend
  - Content API (GraphQL) consumed by any frontend
  - Flexible: Can power web, mobile, or multiple sites
  - Modern approach for content-driven applications
```

#### Tech Stack
```
Database: PostgreSQL + Hasura
  Why:
    - GraphQL API auto-generated from schema
    - Built-in permissions system
    - Real-time subscriptions
    - Mature content management capabilities

Backend: Hasura GraphQL Engine + Node.js Functions
  Why:
    - Hasura handles CRUD automatically
    - Node.js functions for custom logic (media upload, email, etc.)
    - Minimal backend code needed

Frontend: React + Vite + Apollo Client
  Why:
    - Apollo Client for GraphQL integration
    - Component-based UI for admin dashboard
    - Fast development with Vite
```

#### Key Architectural Decisions

**1. Content Model**
```
Decision: Flexible content types with custom fields
Structure:
  - Core entities: posts, pages, media
  - Taxonomy: categories (hierarchical), tags (flat)
  - Relationships: many-to-many for tags, one-to-many for categories
  - Versioning: Store revisions in separate table
```

**2. Permission System**
```
Decision: Role-Based Access Control (RBAC) via Hasura
Levels:
  - User roles: admin, editor, author, contributor, viewer
  - Content ownership: Users own their content
  - Publish permissions: Only editor/admin can publish
Implementation: Hasura permission rules on tables
```

**3. Media Storage**
```
Decision: Cloud storage (AWS S3 / Cloudflare R2) + metadata in PostgreSQL
Flow:
  1. Upload file via Node.js function
  2. Store in S3/R2
  3. Save metadata (URL, size, type) in media table
  4. Return media record via GraphQL
```

**4. Publishing Workflow**
```
Decision: Status-based workflow with scheduled publishing
States: draft → review → scheduled → published → archived
Implementation:
  - Status field on content
  - Scheduled_at timestamp for future publishing
  - Cron job checks scheduled_at and publishes
```

**5. Content Versioning**
```
Decision: Snapshot-based revisions
Structure:
  - Main post table has current version
  - Revisions table stores historical snapshots
  - Can restore any previous revision
```

---

### 2. Database Agent Output

**What it would generate:**

#### Database Schema (20-25 files)

**Files:**
```
database/
├── migrations/
│   ├── 001_create_users_roles.sql
│   ├── 002_create_posts.sql
│   ├── 003_create_pages.sql
│   ├── 004_create_categories.sql
│   ├── 005_create_tags.sql
│   ├── 006_create_media.sql
│   ├── 007_create_post_tags.sql
│   ├── 008_create_revisions.sql
│   ├── 009_create_comments.sql          # Optional
│   └── 010_create_indexes.sql
├── hasura/
│   ├── metadata/
│   │   ├── databases.yaml
│   │   ├── tables.yaml
│   │   ├── permissions.yaml
│   │   └── relationships.yaml
│   ├── config.yaml
│   └── seeds/
│       └── initial_data.sql
├── types/
│   └── graphql.ts                        # Generated TypeScript types
└── docs/
    ├── DATABASE.md
    ├── HASURA_SETUP.md
    └── GRAPHQL_SCHEMA.md

.env.example
README.md
docker-compose.yml                         # Run Hasura + PostgreSQL locally
```

#### Key Tables

**users (extends Hasura auth)**
```sql
CREATE TABLE users (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  email TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  role TEXT DEFAULT 'author', -- admin, editor, author, contributor, viewer
  avatar_url TEXT,
  bio TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

**posts**
```sql
CREATE TABLE posts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  title TEXT NOT NULL,
  slug TEXT UNIQUE NOT NULL,
  content TEXT,                           -- Rich text content (HTML or Markdown)
  excerpt TEXT,
  status TEXT DEFAULT 'draft',            -- draft, review, scheduled, published, archived
  author_id UUID REFERENCES users(id) NOT NULL,
  category_id UUID REFERENCES categories(id),
  featured_image_id UUID REFERENCES media(id),

  -- SEO fields
  meta_title TEXT,
  meta_description TEXT,
  meta_keywords TEXT[],

  -- Publishing
  published_at TIMESTAMPTZ,
  scheduled_at TIMESTAMPTZ,

  -- Timestamps
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_posts_slug ON posts(slug);
CREATE INDEX idx_posts_status ON posts(status);
CREATE INDEX idx_posts_author ON posts(author_id);
CREATE INDEX idx_posts_published ON posts(published_at);
```

**pages**
```sql
CREATE TABLE pages (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  title TEXT NOT NULL,
  slug TEXT UNIQUE NOT NULL,
  content TEXT,
  template TEXT DEFAULT 'default',        -- default, landing, about, contact
  status TEXT DEFAULT 'draft',
  author_id UUID REFERENCES users(id) NOT NULL,

  -- SEO fields
  meta_title TEXT,
  meta_description TEXT,

  published_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

**categories**
```sql
CREATE TABLE categories (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name TEXT NOT NULL,
  slug TEXT UNIQUE NOT NULL,
  description TEXT,
  parent_id UUID REFERENCES categories(id), -- For hierarchical categories
  created_at TIMESTAMPTZ DEFAULT NOW()
);
```

**tags**
```sql
CREATE TABLE tags (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name TEXT NOT NULL,
  slug TEXT UNIQUE NOT NULL,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
```

**post_tags (many-to-many)**
```sql
CREATE TABLE post_tags (
  post_id UUID REFERENCES posts(id) ON DELETE CASCADE,
  tag_id UUID REFERENCES tags(id) ON DELETE CASCADE,
  PRIMARY KEY (post_id, tag_id)
);
```

**media**
```sql
CREATE TABLE media (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  filename TEXT NOT NULL,
  original_filename TEXT NOT NULL,
  mime_type TEXT NOT NULL,
  size_bytes INTEGER NOT NULL,
  url TEXT NOT NULL,                      -- S3/R2 URL
  thumbnail_url TEXT,

  -- Metadata
  alt_text TEXT,
  caption TEXT,
  description TEXT,

  -- Organization
  folder TEXT,                            -- e.g., "blog", "products"

  -- Upload info
  uploaded_by UUID REFERENCES users(id),
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_media_filename ON media(filename);
CREATE INDEX idx_media_type ON media(mime_type);
```

**revisions**
```sql
CREATE TABLE revisions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  post_id UUID REFERENCES posts(id) ON DELETE CASCADE,
  content_snapshot JSONB NOT NULL,        -- Full snapshot of post at that time
  created_by UUID REFERENCES users(id),
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_revisions_post ON revisions(post_id);
```

**comments (Optional)**
```sql
CREATE TABLE comments (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  post_id UUID REFERENCES posts(id) ON DELETE CASCADE,
  author_name TEXT NOT NULL,
  author_email TEXT NOT NULL,
  content TEXT NOT NULL,
  status TEXT DEFAULT 'pending',          -- pending, approved, spam
  created_at TIMESTAMPTZ DEFAULT NOW()
);
```

#### Hasura Permissions

**Posts - Author Role**
```yaml
# Authors can only see their own drafts
- role: author
  permission:
    columns: "*"
    filter:
      _or:
        - status: { _eq: "published" }     # Can see all published posts
        - author_id: { _eq: "X-Hasura-User-Id" } # Can see own drafts
    check:
      author_id: { _eq: "X-Hasura-User-Id" } # Can only insert own posts
```

**Posts - Editor Role**
```yaml
# Editors can see and edit everything
- role: editor
  permission:
    columns: "*"
    filter: {}                              # No filter - see all
    check: {}                               # Can create/edit all
```

**Posts - Viewer Role**
```yaml
# Viewers can only see published content
- role: viewer
  permission:
    columns:
      - id
      - title
      - slug
      - content
      - excerpt
      - published_at
    filter:
      status: { _eq: "published" }
```

#### GraphQL Schema (Auto-generated by Hasura)

**Queries**
```graphql
# Get all published posts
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
    author {
      name
      avatar_url
    }
    category {
      name
      slug
    }
    tags {
      tag {
        name
        slug
      }
    }
    featured_image {
      url
      alt_text
    }
  }
}

# Get single post by slug
query GetPostBySlug($slug: String!) {
  posts(where: { slug: { _eq: $slug } }) {
    id
    title
    slug
    content
    excerpt
    meta_title
    meta_description
    published_at
    author {
      name
      bio
      avatar_url
    }
    category {
      name
      slug
    }
    tags {
      tag {
        name
        slug
      }
    }
  }
}

# Get user's drafts
query GetMyDrafts {
  posts(
    where: {
      author_id: { _eq: "current-user-id" }
      status: { _eq: "draft" }
    }
    order_by: { updated_at: desc }
  ) {
    id
    title
    status
    updated_at
  }
}
```

**Mutations**
```graphql
# Create post
mutation CreatePost($object: posts_insert_input!) {
  insert_posts_one(object: $object) {
    id
    title
    slug
    status
  }
}

# Update post
mutation UpdatePost($id: uuid!, $changes: posts_set_input!) {
  update_posts_by_pk(pk_columns: { id: $id }, _set: $changes) {
    id
    title
    status
    updated_at
  }
}

# Publish post
mutation PublishPost($id: uuid!) {
  update_posts_by_pk(
    pk_columns: { id: $id }
    _set: { status: "published", published_at: "now()" }
  ) {
    id
    status
    published_at
  }
}

# Delete post
mutation DeletePost($id: uuid!) {
  delete_posts_by_pk(id: $id) {
    id
  }
}
```

**Subscriptions (Real-time)**
```graphql
# Watch for new published posts
subscription OnNewPost {
  posts(
    where: { status: { _eq: "published" } }
    order_by: { published_at: desc }
    limit: 10
  ) {
    id
    title
    published_at
  }
}
```

---

### 3. Backend Agent Output

**What it would generate:**

#### Backend Functions (25-30 files)

**Project Structure:**
```
backend/
├── functions/
│   ├── media/
│   │   ├── upload.ts              # Handle file uploads to S3/R2
│   │   ├── delete.ts              # Delete file from storage
│   │   └── resize.ts              # Image resizing
│   ├── posts/
│   │   ├── generateSlug.ts        # Auto-generate URL slug
│   │   ├── createRevision.ts      # Save revision snapshot
│   │   └── scheduledPublish.ts    # Cron job for scheduled posts
│   ├── auth/
│   │   ├── signup.ts              # User registration
│   │   └── updateProfile.ts       # Update user profile
│   └── email/
│       └── notifications.ts       # Email notifications
├── lib/
│   ├── hasura.ts                  # Hasura admin client
│   ├── storage.ts                 # S3/R2 client
│   ├── email.ts                   # Email service (SendGrid/SES)
│   └── imageProcessing.ts         # Sharp for image manipulation
├── types/
│   └── index.ts
└── utils/
    ├── slugify.ts
    ├── validateImage.ts
    └── errors.ts

hasura/
├── actions/                        # Custom Hasura actions
│   ├── uploadMedia.yaml
│   ├── publishScheduledPosts.yaml
│   └── createRevision.yaml
└── events/                         # Hasura event triggers
    ├── onPostCreated.yaml
    └── onPostPublished.yaml

tests/
├── upload.test.ts
├── slug.test.ts
└── permissions.test.ts

package.json
tsconfig.json
.env.example
README.md
```

#### Key Backend Functions

**Media Upload (Hasura Action)**
```typescript
// functions/media/upload.ts
import { S3Client, PutObjectCommand } from '@aws-sdk/client-s3';
import sharp from 'sharp';
import { v4 as uuidv4 } from 'uuid';

export async function uploadMedia(req, res) {
  const { file, userId } = req.body.input;

  // Validate file type
  const allowedTypes = ['image/jpeg', 'image/png', 'image/gif', 'image/webp'];
  if (!allowedTypes.includes(file.mimetype)) {
    throw new Error('Invalid file type');
  }

  // Generate unique filename
  const fileId = uuidv4();
  const ext = file.mimetype.split('/')[1];
  const filename = `${fileId}.${ext}`;

  // Upload original to S3
  const s3Client = new S3Client({ region: process.env.AWS_REGION });
  await s3Client.send(new PutObjectCommand({
    Bucket: process.env.S3_BUCKET,
    Key: `media/${filename}`,
    Body: file.buffer,
    ContentType: file.mimetype,
  }));

  // Create thumbnail
  const thumbnail = await sharp(file.buffer)
    .resize(300, 300, { fit: 'cover' })
    .toBuffer();

  await s3Client.send(new PutObjectCommand({
    Bucket: process.env.S3_BUCKET,
    Key: `media/thumbnails/${filename}`,
    Body: thumbnail,
    ContentType: file.mimetype,
  }));

  // Return media record to insert into DB
  return {
    filename,
    original_filename: file.originalname,
    mime_type: file.mimetype,
    size_bytes: file.size,
    url: `https://${process.env.S3_BUCKET}.s3.amazonaws.com/media/${filename}`,
    thumbnail_url: `https://${process.env.S3_BUCKET}.s3.amazonaws.com/media/thumbnails/${filename}`,
    uploaded_by: userId,
  };
}
```

**Scheduled Publishing (Cron Job)**
```typescript
// functions/posts/scheduledPublish.ts
import { hasuraAdminClient } from '../lib/hasura';

export async function publishScheduledPosts() {
  const now = new Date().toISOString();

  // Find posts that are scheduled and due
  const { data } = await hasuraAdminClient.query({
    query: gql`
      query GetScheduledPosts($now: timestamptz!) {
        posts(
          where: {
            status: { _eq: "scheduled" }
            scheduled_at: { _lte: $now }
          }
        ) {
          id
        }
      }
    `,
    variables: { now },
  });

  // Publish each post
  for (const post of data.posts) {
    await hasuraAdminClient.mutate({
      mutation: gql`
        mutation PublishPost($id: uuid!, $now: timestamptz!) {
          update_posts_by_pk(
            pk_columns: { id: $id }
            _set: { status: "published", published_at: $now }
          ) {
            id
          }
        }
      `,
      variables: { id: post.id, now },
    });
  }

  return { published: data.posts.length };
}
```

**Auto-generate Slug**
```typescript
// functions/posts/generateSlug.ts
import slugify from 'slugify';
import { hasuraAdminClient } from '../lib/hasura';

export async function generateSlug(title: string): Promise<string> {
  let slug = slugify(title, { lower: true, strict: true });

  // Check if slug exists
  const { data } = await hasuraAdminClient.query({
    query: gql`
      query CheckSlug($slug: String!) {
        posts(where: { slug: { _eq: $slug } }) {
          id
        }
      }
    `,
    variables: { slug },
  });

  // If exists, append number
  if (data.posts.length > 0) {
    let counter = 1;
    while (true) {
      const newSlug = `${slug}-${counter}`;
      const { data: checkData } = await hasuraAdminClient.query({
        query: gql`
          query CheckSlug($slug: String!) {
            posts(where: { slug: { _eq: $slug } }) {
              id
            }
          }
        `,
        variables: { slug: newSlug },
      });

      if (checkData.posts.length === 0) {
        slug = newSlug;
        break;
      }
      counter++;
    }
  }

  return slug;
}
```

---

### 4. Frontend Agent Output

**What it would generate:**

#### Admin Dashboard (90-110 files)

**Project Structure:**
```
frontend/
├── src/
│   ├── components/
│   │   ├── ui/                    # Reusable UI components
│   │   │   ├── Button.tsx
│   │   │   ├── Input.tsx
│   │   │   ├── Select.tsx
│   │   │   ├── Modal.tsx
│   │   │   ├── Card.tsx
│   │   │   ├── Badge.tsx
│   │   │   ├── Tabs.tsx
│   │   │   ├── Dropdown.tsx
│   │   │   └── ...
│   │   ├── layout/
│   │   │   ├── AdminLayout.tsx    # Main admin layout
│   │   │   ├── Sidebar.tsx        # Navigation sidebar
│   │   │   ├── Header.tsx         # Top bar with user menu
│   │   │   └── PublicLayout.tsx   # Public site layout
│   │   ├── editor/
│   │   │   ├── RichTextEditor.tsx # WYSIWYG editor (TipTap/Slate)
│   │   │   ├── MarkdownEditor.tsx # Alternative markdown editor
│   │   │   ├── EditorToolbar.tsx  # Formatting toolbar
│   │   │   └── MediaEmbed.tsx     # Embed media in content
│   │   ├── posts/
│   │   │   ├── PostList.tsx       # List of posts
│   │   │   ├── PostCard.tsx       # Post preview card
│   │   │   ├── PostEditor.tsx     # Main post editor
│   │   │   ├── PostSettings.tsx   # Sidebar: category, tags, featured image
│   │   │   ├── PostStatus.tsx     # Status badge and actions
│   │   │   ├── PostFilters.tsx    # Filter by status, category, author
│   │   │   └── QuickEdit.tsx      # Inline quick edit
│   │   ├── pages/
│   │   │   ├── PageList.tsx
│   │   │   ├── PageEditor.tsx
│   │   │   └── TemplateSelector.tsx
│   │   ├── media/
│   │   │   ├── MediaLibrary.tsx   # Grid view of media
│   │   │   ├── MediaUploader.tsx  # Drag-and-drop upload
│   │   │   ├── MediaItem.tsx      # Media card with preview
│   │   │   ├── MediaDetail.tsx    # Edit metadata modal
│   │   │   ├── MediaPicker.tsx    # Select media in post editor
│   │   │   └── FolderTree.tsx     # Folder navigation
│   │   ├── categories/
│   │   │   ├── CategoryList.tsx
│   │   │   ├── CategoryTree.tsx   # Hierarchical view
│   │   │   └── CategoryForm.tsx
│   │   ├── tags/
│   │   │   ├── TagList.tsx
│   │   │   ├── TagInput.tsx       # Autocomplete tag input
│   │   │   └── TagManager.tsx
│   │   ├── users/
│   │   │   ├── UserList.tsx
│   │   │   ├── UserForm.tsx
│   │   │   └── RoleSelector.tsx
│   │   ├── revisions/
│   │   │   ├── RevisionHistory.tsx
│   │   │   ├── RevisionCompare.tsx # Diff view
│   │   │   └── RestoreRevision.tsx
│   │   └── seo/
│   │       ├── SEOPanel.tsx       # SEO settings panel
│   │       └── MetaPreview.tsx    # Google preview
│   ├── pages/
│   │   ├── admin/
│   │   │   ├── Dashboard.tsx      # Admin dashboard
│   │   │   ├── Posts.tsx          # All posts page
│   │   │   ├── NewPost.tsx        # Create new post
│   │   │   ├── EditPost.tsx       # Edit post page
│   │   │   ├── Pages.tsx
│   │   │   ├── Media.tsx
│   │   │   ├── Categories.tsx
│   │   │   ├── Tags.tsx
│   │   │   └── Settings.tsx
│   │   ├── auth/
│   │   │   ├── Login.tsx
│   │   │   └── Signup.tsx
│   │   └── public/                # Public-facing site examples
│   │       ├── Home.tsx           # Homepage with featured posts
│   │       ├── Blog.tsx           # Blog listing page
│   │       ├── BlogPost.tsx       # Single post page
│   │       ├── Page.tsx           # Static page renderer
│   │       ├── Category.tsx       # Posts by category
│   │       ├── Tag.tsx            # Posts by tag
│   │       └── Search.tsx         # Search results page
│   ├── graphql/
│   │   ├── queries/
│   │   │   ├── posts.ts
│   │   │   ├── pages.ts
│   │   │   ├── media.ts
│   │   │   └── categories.ts
│   │   ├── mutations/
│   │   │   ├── posts.ts
│   │   │   ├── media.ts
│   │   │   └── users.ts
│   │   └── subscriptions/
│   │       └── posts.ts
│   ├── hooks/
│   │   ├── useAuth.ts
│   │   ├── usePosts.ts
│   │   ├── usePages.ts
│   │   ├── useMedia.ts
│   │   ├── useCategories.ts
│   │   ├── useTags.ts
│   │   ├── useRevisions.ts
│   │   └── usePermissions.ts
│   ├── contexts/
│   │   ├── AuthContext.tsx
│   │   └── EditorContext.tsx      # Shared editor state
│   ├── lib/
│   │   ├── apollo.ts              # Apollo Client setup
│   │   └── graphql-client.ts
│   ├── utils/
│   │   ├── formatDate.ts
│   │   ├── truncate.ts
│   │   └── validation.ts
│   └── styles/
│       └── index.css
├── public/
├── index.html
├── package.json
├── vite.config.ts
├── tailwind.config.js
├── .env.example
└── README.md
```

#### Key UI Features

**Admin Dashboard**
```tsx
// Shows:
// - Welcome message with user role
// - Quick stats (total posts, published, drafts, scheduled)
// - Recent posts list (last 10)
// - Quick actions (New Post, Media Upload)
// - Publishing calendar (scheduled posts)
```

**Post Editor**
```tsx
// Main editor with:
// - Title input (auto-generates slug)
// - Rich text editor (TipTap with formatting toolbar)
// - Sidebar:
//   - Status (Draft/Review/Scheduled/Published)
//   - Publish date/time picker
//   - Category dropdown
//   - Tag autocomplete
//   - Featured image picker
//   - SEO panel (meta title, description, keywords)
//   - Revision history
// - Action buttons: Save Draft, Preview, Publish
// - Auto-save indicator
```

**Media Library**
```tsx
// Features:
// - Grid view with thumbnails
// - List view option
// - Upload button (opens drag-and-drop modal)
// - Search by filename
// - Filter by type (images, videos, documents)
// - Folder navigation
// - Bulk actions (delete, move to folder)
// - Click to view details/edit metadata
```

**Post List Page**
```tsx
// Table view with columns:
// - Title
// - Author (with avatar)
// - Category
// - Status badge
// - Published date
// - Actions (Edit, Quick Edit, Trash)
//
// Features:
// - Filters: Status, Category, Author, Date range
// - Search by title
// - Bulk actions (Delete, Change Status)
// - Sortable columns
// - Pagination
```

**Rich Text Editor Integration**
```tsx
// Using TipTap editor with:
// - Bold, Italic, Underline, Strikethrough
// - Headings (H1-H6)
// - Lists (ordered, unordered)
// - Links
// - Images (from media library)
// - Blockquotes
// - Code blocks with syntax highlighting
// - Tables
// - Horizontal rule
// - Undo/Redo
// - Markdown shortcuts
```

**SEO Panel**
```tsx
// SEO settings:
// - Meta Title (with character count, 60 max)
// - Meta Description (with character count, 160 max)
// - Keywords (tag input)
// - Google search preview
// - Facebook Open Graph preview
// - Twitter Card preview
```

**Revision History**
```tsx
// Shows:
// - List of all revisions with timestamp and author
// - Click to preview revision
// - Compare two revisions (diff view)
// - Restore revision button
// - Current version indicator
```

---

### Public-Facing Pages (Example Implementation)

These pages demonstrate how to consume the GraphQL API in your own web app.

**Homepage**
```tsx
// pages/public/Home.tsx
import { useQuery, gql } from '@apollo/client';

const GET_FEATURED_POSTS = gql`
  query GetFeaturedPosts {
    posts(
      where: { status: { _eq: "published" } }
      order_by: { published_at: desc }
      limit: 6
    ) {
      id
      title
      slug
      excerpt
      published_at
      featured_image {
        url
        alt_text
      }
      author {
        name
        avatar_url
      }
      category {
        name
        slug
      }
    }
  }
`;

export function Home() {
  const { data, loading } = useQuery(GET_FEATURED_POSTS);

  return (
    <div className="container mx-auto px-4 py-8">
      <h1>Latest Posts</h1>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {data?.posts.map(post => (
          <article key={post.id} className="card">
            <img src={post.featured_image?.url} alt={post.featured_image?.alt_text} />
            <div className="p-4">
              <span className="text-sm text-gray-500">{post.category.name}</span>
              <h2 className="text-xl font-bold">{post.title}</h2>
              <p className="text-gray-600">{post.excerpt}</p>
              <Link to={`/blog/${post.slug}`}>Read More →</Link>
            </div>
          </article>
        ))}
      </div>
    </div>
  );
}
```

**Blog Listing Page**
```tsx
// pages/public/Blog.tsx
import { useQuery, gql } from '@apollo/client';

const GET_POSTS = gql`
  query GetPosts($offset: Int!, $limit: Int!) {
    posts(
      where: { status: { _eq: "published" } }
      order_by: { published_at: desc }
      offset: $offset
      limit: $limit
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
    posts_aggregate(where: { status: { _eq: "published" } }) {
      aggregate {
        count
      }
    }
  }
`;

export function Blog() {
  const [page, setPage] = useState(1);
  const limit = 10;
  const offset = (page - 1) * limit;

  const { data, loading } = useQuery(GET_POSTS, {
    variables: { offset, limit }
  });

  const totalPosts = data?.posts_aggregate.aggregate.count || 0;
  const totalPages = Math.ceil(totalPosts / limit);

  return (
    <div className="container mx-auto px-4 py-8">
      <h1>Blog</h1>

      {/* Post list */}
      <div className="space-y-8">
        {data?.posts.map(post => (
          <article key={post.id} className="flex gap-6">
            <img
              src={post.featured_image?.url}
              alt={post.featured_image?.alt_text}
              className="w-64 h-48 object-cover rounded"
            />
            <div className="flex-1">
              <div className="flex items-center gap-2 text-sm text-gray-500 mb-2">
                <span>{post.category.name}</span>
                <span>•</span>
                <span>{new Date(post.published_at).toLocaleDateString()}</span>
              </div>
              <h2 className="text-2xl font-bold mb-2">
                <Link to={`/blog/${post.slug}`}>{post.title}</Link>
              </h2>
              <p className="text-gray-600 mb-4">{post.excerpt}</p>
              <div className="flex items-center gap-4">
                <div className="flex items-center gap-2">
                  <img src={post.author.avatar_url} className="w-8 h-8 rounded-full" />
                  <span className="text-sm">{post.author.name}</span>
                </div>
                <div className="flex gap-2">
                  {post.tags.map(({ tag }) => (
                    <Link
                      key={tag.slug}
                      to={`/tag/${tag.slug}`}
                      className="text-xs bg-gray-100 px-2 py-1 rounded"
                    >
                      {tag.name}
                    </Link>
                  ))}
                </div>
              </div>
            </div>
          </article>
        ))}
      </div>

      {/* Pagination */}
      <div className="mt-8 flex justify-center gap-2">
        {Array.from({ length: totalPages }, (_, i) => (
          <button
            key={i}
            onClick={() => setPage(i + 1)}
            className={page === i + 1 ? 'active' : ''}
          >
            {i + 1}
          </button>
        ))}
      </div>
    </div>
  );
}
```

**Single Post Page**
```tsx
// pages/public/BlogPost.tsx
import { useQuery, gql } from '@apollo/client';
import { useParams } from 'react-router-dom';
import { Helmet } from 'react-helmet-async';

const GET_POST_BY_SLUG = gql`
  query GetPost($slug: String!) {
    posts(
      where: {
        slug: { _eq: $slug }
        status: { _eq: "published" }
      }
    ) {
      id
      title
      content
      published_at
      meta_title
      meta_description
      meta_keywords
      featured_image {
        url
        alt_text
      }
      author {
        name
        bio
        avatar_url
      }
      category {
        name
        slug
      }
      tags {
        tag {
          name
          slug
        }
      }
    }
  }
`;

export function BlogPost() {
  const { slug } = useParams();
  const { data, loading, error } = useQuery(GET_POST_BY_SLUG, {
    variables: { slug }
  });

  if (loading) return <div>Loading...</div>;
  if (error || !data?.posts[0]) return <div>Post not found</div>;

  const post = data.posts[0];

  return (
    <>
      {/* SEO Meta Tags */}
      <Helmet>
        <title>{post.meta_title || post.title}</title>
        <meta name="description" content={post.meta_description || post.excerpt} />
        <meta name="keywords" content={post.meta_keywords?.join(', ')} />
        <meta property="og:title" content={post.meta_title || post.title} />
        <meta property="og:description" content={post.meta_description} />
        <meta property="og:image" content={post.featured_image?.url} />
      </Helmet>

      <article className="container mx-auto px-4 py-8 max-w-4xl">
        {/* Hero Image */}
        {post.featured_image && (
          <img
            src={post.featured_image.url}
            alt={post.featured_image.alt_text}
            className="w-full h-96 object-cover rounded-lg mb-8"
          />
        )}

        {/* Post Header */}
        <header className="mb-8">
          <div className="flex items-center gap-2 text-sm text-gray-500 mb-4">
            <Link to={`/category/${post.category.slug}`}>
              {post.category.name}
            </Link>
            <span>•</span>
            <time>{new Date(post.published_at).toLocaleDateString()}</time>
          </div>

          <h1 className="text-4xl font-bold mb-6">{post.title}</h1>

          {/* Author Info */}
          <div className="flex items-center gap-4">
            <img
              src={post.author.avatar_url}
              alt={post.author.name}
              className="w-12 h-12 rounded-full"
            />
            <div>
              <div className="font-medium">{post.author.name}</div>
              <div className="text-sm text-gray-500">{post.author.bio}</div>
            </div>
          </div>
        </header>

        {/* Post Content */}
        <div
          className="prose prose-lg max-w-none mb-8"
          dangerouslySetInnerHTML={{ __html: post.content }}
        />

        {/* Tags */}
        <div className="flex gap-2 mb-8">
          {post.tags.map(({ tag }) => (
            <Link
              key={tag.slug}
              to={`/tag/${tag.slug}`}
              className="bg-gray-100 px-3 py-1 rounded-full text-sm hover:bg-gray-200"
            >
              #{tag.name}
            </Link>
          ))}
        </div>
      </article>
    </>
  );
}
```

**Category Page**
```tsx
// pages/public/Category.tsx
import { useQuery, gql } from '@apollo/client';
import { useParams } from 'react-router-dom';

const GET_POSTS_BY_CATEGORY = gql`
  query GetPostsByCategory($categorySlug: String!) {
    categories(where: { slug: { _eq: $categorySlug } }) {
      id
      name
      description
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
        author { name }
      }
    }
  }
`;

export function Category() {
  const { slug } = useParams();
  const { data, loading } = useQuery(GET_POSTS_BY_CATEGORY, {
    variables: { categorySlug: slug }
  });

  const category = data?.categories[0];

  return (
    <div className="container mx-auto px-4 py-8">
      <h1>{category?.name}</h1>
      {category?.description && <p className="text-gray-600">{category.description}</p>}

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mt-8">
        {category?.posts.map(post => (
          <article key={post.id}>
            {/* Post card */}
          </article>
        ))}
      </div>
    </div>
  );
}
```

**Tag Page**
```tsx
// pages/public/Tag.tsx
import { useQuery, gql } from '@apollo/client';
import { useParams } from 'react-router-dom';

const GET_POSTS_BY_TAG = gql`
  query GetPostsByTag($tagSlug: String!) {
    tags(where: { slug: { _eq: $tagSlug } }) {
      id
      name
      post_tags {
        post {
          id
          title
          slug
          excerpt
          published_at
          featured_image { url, alt_text }
          author { name }
        }
      }
    }
  }
`;

export function Tag() {
  const { slug } = useParams();
  const { data, loading } = useQuery(GET_POSTS_BY_TAG, {
    variables: { tagSlug: slug }
  });

  const tag = data?.tags[0];
  const posts = tag?.post_tags.map(pt => pt.post) || [];

  return (
    <div className="container mx-auto px-4 py-8">
      <h1>Posts tagged with "{tag?.name}"</h1>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mt-8">
        {posts.map(post => (
          <article key={post.id}>
            {/* Post card */}
          </article>
        ))}
      </div>
    </div>
  );
}
```

**Static Page Renderer**
```tsx
// pages/public/Page.tsx
import { useQuery, gql } from '@apollo/client';
import { useParams } from 'react-router-dom';

const GET_PAGE_BY_SLUG = gql`
  query GetPage($slug: String!) {
    pages(
      where: {
        slug: { _eq: $slug }
        status: { _eq: "published" }
      }
    ) {
      id
      title
      content
      meta_title
      meta_description
      template
    }
  }
`;

export function Page() {
  const { slug } = useParams();
  const { data, loading, error } = useQuery(GET_PAGE_BY_SLUG, {
    variables: { slug }
  });

  if (loading) return <div>Loading...</div>;
  if (error || !data?.pages[0]) return <div>Page not found</div>;

  const page = data.pages[0];

  return (
    <div className="container mx-auto px-4 py-8 max-w-4xl">
      <h1 className="text-4xl font-bold mb-8">{page.title}</h1>
      <div
        className="prose prose-lg max-w-none"
        dangerouslySetInnerHTML={{ __html: page.content }}
      />
    </div>
  );
}
```

**Search Page**
```tsx
// pages/public/Search.tsx
import { useQuery, gql } from '@apollo/client';
import { useSearchParams } from 'react-router-dom';

const SEARCH_POSTS = gql`
  query SearchPosts($searchTerm: String!) {
    posts(
      where: {
        status: { _eq: "published" }
        _or: [
          { title: { _ilike: $searchTerm } }
          { content: { _ilike: $searchTerm } }
          { excerpt: { _ilike: $searchTerm } }
        ]
      }
      order_by: { published_at: desc }
    ) {
      id
      title
      slug
      excerpt
      published_at
      featured_image { url, alt_text }
      author { name }
    }
  }
`;

export function Search() {
  const [searchParams] = useSearchParams();
  const query = searchParams.get('q') || '';

  const { data, loading } = useQuery(SEARCH_POSTS, {
    variables: { searchTerm: `%${query}%` },
    skip: !query
  });

  return (
    <div className="container mx-auto px-4 py-8">
      <h1>Search Results for "{query}"</h1>

      {loading && <div>Searching...</div>}

      {data && (
        <div className="mt-8">
          <p className="text-gray-600 mb-6">
            Found {data.posts.length} result(s)
          </p>

          <div className="space-y-6">
            {data.posts.map(post => (
              <article key={post.id}>
                {/* Post card */}
              </article>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
```

---

## Comparison: Blog vs CMS

| Feature | Simple Blog | Full CMS |
|---------|------------|----------|
| **Complexity** | Low | Medium-High |
| **Content Types** | Posts only | Posts, Pages, Custom types |
| **Media Management** | Basic uploads | Full library with organization |
| **Publishing** | Draft/Published | Draft/Review/Scheduled/Published |
| **Versioning** | No | Full revision history |
| **SEO** | Basic | Advanced (meta tags, previews) |
| **Users** | Single author | Multi-user with roles |
| **Permissions** | None | Role-based (5 roles) |
| **GraphQL** | Optional | Core architecture |
| **Backend Files** | ~20 files | ~30 files |
| **Frontend Files** | ~40 files | ~110 files |
| **Total Files** | ~70 files | ~160 files |
| **Lines of Code** | ~10,000 | ~30,000 |
| **Development Time** | 1-2 weeks | 4-6 weeks |

---

## Estimated Output

### File Count
- **Database**: ~22 files (migrations, Hasura metadata, types, docs)
- **Backend**: ~30 files (functions, actions, events, tests)
- **Frontend**: ~125 files (components, pages, hooks, GraphQL queries)
  - Admin dashboard: ~90 files
  - Public pages: ~35 files (examples showing API consumption)
- **Total**: ~177 files

### Lines of Code (Approximate)
- **Database**: ~3,000 lines (SQL + Hasura config + types)
- **Backend**: ~4,000 lines (TypeScript functions)
- **Frontend**: ~28,000 lines (React/TypeScript)
  - Admin: ~18,000 lines
  - Public examples: ~10,000 lines
- **Total**: ~35,000 lines

### Key Technologies
- **Database**: PostgreSQL + Hasura GraphQL Engine
- **Backend**: Node.js + TypeScript + AWS SDK (S3)
- **Frontend**: React + Vite + Apollo Client + TipTap (editor)
- **Styling**: Tailwind CSS
- **Deployment**: Docker Compose (Hasura + PostgreSQL), Vercel (frontend)

---

## Additional Features to Consider

Optional features that could be added:

1. **Multi-language Support**: Content in multiple languages
2. **Custom Post Types**: Products, events, portfolios
3. **Advanced Search**: Full-text search with Algolia/Meilisearch
4. **Comments System**: Built-in comments with moderation
5. **Email Notifications**: Notify editors on new submissions
6. **Content Import/Export**: Bulk import from CSV/JSON
7. **API Keys**: Allow external apps to access content
8. **Webhooks**: Trigger external actions on publish
9. **Content Calendar**: Visual calendar for planning
10. **Analytics**: Page views, popular posts

Any of these can be included in the initial task description.

---

## Advantages of Hasura + GraphQL

1. **Rapid Development**: Auto-generated GraphQL API
2. **Type Safety**: GraphQL schema provides TypeScript types
3. **Real-time**: Built-in subscriptions for live updates
4. **Powerful Queries**: GraphQL enables flexible data fetching
5. **No Over-fetching**: Request only the data you need
6. **Built-in Permissions**: Row-level security via Hasura roles
7. **Developer Experience**: GraphQL playground for testing
8. **Scalable**: Hasura is production-ready and performant

---

## Project Structure: Two Applications

The generated CMS consists of **two separate applications in one codebase**:

### 1. Admin Dashboard (Content Management)
**Purpose**: Content editors use this to create/edit/publish content
**Users**: Admin, Editor, Author, Contributor (authenticated)
**Routes**: `/admin/*`
**Example**: `https://admin.yoursite.com` or `https://yoursite.com/admin`

**Key Features:**
- Post/page editor with rich text
- Media library
- User management
- Publishing workflow
- SEO tools

### 2. Public Example Pages (API Consumer)
**Purpose**: Example implementation showing how YOUR web app consumes the GraphQL API
**Users**: Public visitors (anonymous)
**Routes**: `/`, `/blog`, `/blog/:slug`, etc.
**Example**: `https://www.yoursite.com`

**Key Features:**
- Homepage with featured posts
- Blog listing with pagination
- Single post pages
- Category and tag pages
- Search functionality
- Static page renderer

### How They Connect

Both applications use the **same GraphQL API** but with different permissions:

```typescript
// Admin Dashboard - Authenticated access
const adminClient = new ApolloClient({
  uri: 'https://your-cms.hasura.app/v1/graphql',
  headers: {
    'Authorization': `Bearer ${userToken}`,  // Authenticated
  }
});
// Can create, edit, delete content based on role

// Public Pages - Anonymous access
const publicClient = new ApolloClient({
  uri: 'https://your-cms.hasura.app/v1/graphql',
  headers: {
    'x-hasura-role': 'anonymous',  // Public/read-only
  }
});
// Can only read published content
```

### Using the Public Pages

You have **three options**:

1. **Use as-is**: Deploy the public pages alongside the admin dashboard
2. **Reference implementation**: Study the code to see how to consume the API, then build your own web app
3. **Starting point**: Customize the generated public pages to match your design

The public pages demonstrate:
- How to query posts, pages, categories, tags
- How to handle pagination
- How to implement search
- How to set up SEO meta tags
- How to display rich content

**You can build your own web app in ANY framework** (Next.js, Vue, Svelte, mobile app) using the same GraphQL API.

---

## Deployment Architecture

```
┌─────────────────────────────────────────┐
│  Frontend (React + Vite + Apollo)       │
│  Deployed on: Vercel / Netlify          │
└────────────┬────────────────────────────┘
             │ GraphQL Queries/Mutations
             ↓
┌─────────────────────────────────────────┐
│  Hasura GraphQL Engine                  │
│  Deployed on: Hasura Cloud / AWS / DO   │
└────────────┬───────────────┬────────────┘
             │               │ Custom Functions
             ↓               ↓
┌─────────────────┐  ┌──────────────────┐
│   PostgreSQL    │  │  Node.js Backend │
│   (Data)        │  │  (Media, Email)  │
└─────────────────┘  └──────────────────┘
                              ↓
                     ┌──────────────────┐
                     │  AWS S3 / R2     │
                     │  (Media Storage) │
                     └──────────────────┘
```

---

## Next Steps (If Approved)

1. Create `cms_workflow_example.py`
2. Define the task with all features and requirements
3. Run the workflow: `python examples/cms_workflow_example.py`
4. Output will be generated in: `output/cms-{database,backend,frontend}`

---

## Questions to Consider

Before running the workflow, decide on:

1. **Storage Provider**: AWS S3, Cloudflare R2, or DigitalOcean Spaces?
   - AWS S3: Most popular, pay-as-you-go
   - Cloudflare R2: No egress fees, good for high-traffic sites
   - DigitalOcean Spaces: Simple pricing, includes CDN

2. **Editor**: Rich text (TipTap - recommended) or Markdown?

3. **Comments**: Include comments system for posts?

4. **Custom Content Types**: Beyond posts/pages, any custom types (products, events, etc.)?

5. **Email Service**: SendGrid, AWS SES, or other?

6. **Multi-language**: Support multiple languages?

**Included by default:**
- ✅ Public example pages (you asked for this)
- ✅ Search functionality
- ✅ SEO tools
- ✅ Media library
- ✅ Publishing workflow
- ✅ User roles and permissions

---

## Ready to Execute?

Once you approve this plan, I can:
1. Create the workflow example file
2. Run the complete workflow
3. Generate all ~177 files with full CMS features
4. Provide Hasura setup instructions

**What you'll get:**

**Admin Dashboard (Content Management):**
- Complete headless CMS with GraphQL API
- Rich text editor (TipTap) with media library
- Multi-user with role-based permissions (Admin, Editor, Author, Contributor, Viewer)
- Publishing workflow with scheduling (Draft → Review → Scheduled → Published)
- Revision history with rollback
- SEO optimization tools (meta tags, previews)
- Real-time updates via GraphQL subscriptions
- Media management with folders and metadata

**Public Example Pages (API Consumer Reference):**
- Homepage with featured posts
- Blog listing page with pagination
- Single post page with SEO meta tags
- Category and tag pages
- Search functionality
- Static page renderer
- Complete examples showing how to consume the GraphQL API

**GraphQL API (Hasura):**
- Auto-generated from PostgreSQL schema
- Role-based permissions
- Real-time subscriptions
- GraphQL playground for testing
- Can be consumed by ANY frontend (React, Vue, Next.js, mobile apps)

**Backend Functions:**
- Media upload to S3/R2 with image resizing
- Scheduled publishing (cron job)
- Auto-generate slugs
- Email notifications

Let me know if you want to:
- Modify any features
- Add/remove functionality
- Change technology choices
- **Proceed with generation** ✅
