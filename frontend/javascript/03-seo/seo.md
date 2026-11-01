# SEO for Frontend Applications

## 1. What is SEO?

Search Engine Optimization helps search engines discover, understand, and rank web pages.

```text
Crawl → Render → Index → Rank
```

## 2. Important HTML elements

```html
<title>JavaScript Interview Guide</title>
<meta name="description" content="Simple JavaScript interview notes" />
<link rel="canonical" href="https://example.com/javascript" />

<h1>JavaScript Interview Guide</h1>
<img src="event-loop.png" alt="JavaScript event loop diagram" />
<a href="/promises">Learn Promises</a>
```

Use semantic elements such as `header`, `main`, `nav`, `article`, and `footer`.

## 3. Client-side rendering and SEO

A client-rendered application may initially return little HTML. Content appears after JavaScript runs.

Possible problems:

- Slower discovery and rendering
- Missing metadata on dynamic pages
- Poor link previews
- JavaScript failures hiding content

Use server-side rendering or static generation when public pages need strong SEO.

## 4. Rendering strategies

| Strategy | Good for |
|---|---|
| CSR | Authenticated applications and dashboards |
| SSR | Dynamic public pages requiring SEO |
| SSG | Content that changes infrequently |
| Incremental regeneration | Static pages requiring periodic updates |

## 5. Open Graph metadata

Open Graph controls previews on platforms such as LinkedIn and Facebook.

```html
<meta property="og:title" content="JavaScript Guide" />
<meta property="og:description" content="Simple interview notes" />
<meta property="og:image" content="https://example.com/preview.png" />
<meta property="og:url" content="https://example.com/javascript" />
<meta property="og:type" content="article" />
```

Add equivalent Twitter/X card metadata when required.

## 6. Dynamic metadata in Next.js

```javascript
export async function generateMetadata({ params }) {
  const article = await getArticle(params.slug);

  return {
    title: article.title,
    description: article.summary,
    openGraph: {
      title: article.title,
      description: article.summary,
      images: [article.image]
    }
  };
}
```

## 7. Technical SEO checklist

- One descriptive title per page
- Useful meta description
- One clear `h1`
- Logical heading hierarchy
- Descriptive links
- Image `alt` text
- Canonical URL
- Mobile-friendly layout
- Fast Core Web Vitals
- Valid sitemap and robots rules
- Structured data when useful
- Clean, descriptive URLs

## 8. Interview answer

> I use semantic HTML, unique titles and descriptions, canonical URLs, accessible images, clean links, and good performance. For public React pages, I use SSR or static generation when search engines need complete HTML. I also generate page-specific Open Graph metadata for reliable social previews.
