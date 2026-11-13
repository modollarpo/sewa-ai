import React, { useEffect } from 'react';
import { useLocation } from 'react-router-dom';

export interface SEOProps {
  title: string;
  description: string;
  keywords?: string | string[];
  canonicalPath?: string;
  ogType?: 'website' | 'article';
  ogImage?: string;
  schema?: Record<string, unknown>;
  noindex?: boolean;
}

const BASE_URL = 'https://sewaxai.health';
const DEFAULT_OG_IMAGE = 'https://sewaxai.health/og-image.png';

/**
 * Enterprise-grade SEO Head Manager for SEWA AI (sewaxai.health)
 * Dynamically updates document title, canonical link, meta description, keywords,
 * OpenGraph, Twitter Cards, and JSON-LD schema per route.
 */
export const SEO: React.FC<SEOProps> = ({
  title,
  description,
  keywords,
  canonicalPath,
  ogType = 'website',
  ogImage = DEFAULT_OG_IMAGE,
  schema,
  noindex = false,
}) => {
  const location = useLocation();
  const currentPath = canonicalPath || location.pathname;
  const canonicalUrl = `${BASE_URL}${currentPath === '/' ? '' : currentPath}`;

  const fullTitle = title.includes('SEWA') ? title : `${title} | SEWA AI`;

  const keywordsString = Array.isArray(keywords)
    ? keywords.join(', ')
    : keywords ||
      'autonomous head CT triage, intracranial haemorrhage AI, ICH triage, emergency radiology AI, stroke triage, traumatic brain injury CT, explainable AI radiology, HiResCAM, zero-label domain adaptation, AdaBN, split conformal risk control, DCB0129 clinical safety, DCB0160 deployment, NICE ESF Tier C, NHS PACS AI integration, SEWA AI, sewaxai.health';

  useEffect(() => {
    // 1. Title
    document.title = fullTitle;

    // Helper to update or create a <meta> tag
    const setMetaTag = (attrName: 'name' | 'property', attrValue: string, content: string) => {
      let meta = document.querySelector(`meta[${attrName}="${attrValue}"]`);
      if (!meta) {
        meta = document.createElement('meta');
        meta.setAttribute(attrName, attrValue);
        document.head.appendChild(meta);
      }
      meta.setAttribute('content', content);
    };

    // 2. Primary Meta Tags
    setMetaTag('name', 'description', description);
    setMetaTag('name', 'keywords', keywordsString);
    setMetaTag('name', 'robots', noindex ? 'noindex, nofollow' : 'index, follow, max-image-preview:large, max-snippet:-1');

    // 3. OpenGraph Tags
    setMetaTag('property', 'og:title', fullTitle);
    setMetaTag('property', 'og:description', description);
    setMetaTag('property', 'og:url', canonicalUrl);
    setMetaTag('property', 'og:type', ogType);
    setMetaTag('property', 'og:image', ogImage);

    // 4. Twitter Tags
    setMetaTag('name', 'twitter:title', fullTitle);
    setMetaTag('name', 'twitter:description', description);
    setMetaTag('name', 'twitter:image', ogImage);
    setMetaTag('name', 'twitter:url', canonicalUrl);

    // 5. Canonical Link
    let canonical = document.querySelector('link[rel="canonical"]') as HTMLLinkElement | null;
    if (!canonical) {
      canonical = document.createElement('link');
      canonical.setAttribute('rel', 'canonical');
      document.head.appendChild(canonical);
    }
    canonical.setAttribute('href', canonicalUrl);

    // 6. JSON-LD Page Schema
    let scriptTag = document.getElementById('page-seo-schema') as HTMLScriptElement | null;
    if (schema) {
      if (!scriptTag) {
        scriptTag = document.createElement('script');
        scriptTag.id = 'page-seo-schema';
        scriptTag.type = 'application/ld+json';
        document.head.appendChild(scriptTag);
      }
      scriptTag.textContent = JSON.stringify(schema);
    } else if (scriptTag) {
      scriptTag.remove();
    }

    // Scroll to top on route change if not already handled
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }, [fullTitle, description, keywordsString, canonicalUrl, ogType, ogImage, schema, noindex]);

  return null;
};

export default SEO;
