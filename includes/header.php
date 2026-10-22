<?php
if (session_status() === PHP_SESSION_NONE) {
    session_start();
}
$base = '/nahal-honey'; 
$pageTitle = $pageTitle ?? 'Nahal — Pure & Natural Honey';
?>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title><?php echo htmlspecialchars($pageTitle); ?></title>
  <meta name="description" content="Nahal — pure and natural honey, inspired by nature and brought to your table with care.">

  <!-- Fonts -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:wght@500;600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">

  <!-- Favicon -->
  <link rel="icon" type="image/png" href="<?php echo $base; ?>/assets/favicon.png">

  <!-- Styles -->
  <link rel="stylesheet" href="<?php echo $base; ?>/assets/css/style.css">
</head>
<body>
  <!-- ============ ANNOUNCEMENT BAR ============ -->
<div class="announcement-bar">
  <div class="announcement-track">
    <!-- Group 1 -->
    <span class="announcement-item">✦ GRACE IS THE NAME OF TRUST</span>
    <span class="announcement-item">✦ RETURN POLICY AVAILABLE</span>
    <span class="announcement-item">✦ FAST DELIVERY SERVICE</span>
    <span class="announcement-item">✦ 100% PURE & NATURAL HONEY</span>
    
    <!-- Group 2 (Duplicate for seamless scrolling) -->
    <span class="announcement-item">✦ GRACE IS THE NAME OF TRUST</span>
    <span class="announcement-item">✦ RETURN POLICY AVAILABLE</span>
    <span class="announcement-item">✦ FAST DELIVERY SERVICE</span>
    <span class="announcement-item">✦ 100% PURE & NATURAL HONEY</span>
  </div>
</div>
<!-- =========================================== -->

<header class="site-header" id="siteHeader">
<a class="skip-link" href="#main-content">Skip to content</a>

<header class="site-header" id="siteHeader">
  <div class="container header-inner">
    
    <!-- Left Side: 3 Dots (Menu) -->
    <button class="nav-toggle" id="navToggle" aria-label="Open menu" aria-expanded="false" aria-controls="mainNav">
      <span></span><span></span><span></span>
    </button>

    <!-- Center: Logo -->
    <a href="#home" class="brand" aria-label="Nahal — Pure & Natural home">
      <img src="<?php echo $base; ?>/assets/images/nahal-logo.png"
           alt="Nahal Pure &amp; Natural logo"
           class="brand-logo"
           onerror="this.style.display='none';this.nextElementSibling.style.display='inline';">
      <span class="brand-fallback" style="display:none;">Nahal</span>
    </a>

    <!-- Right Side: Search Box -->
    <div class="header-right">
      <form class="header-search" action="#products" method="GET">
        <input type="text" name="search" placeholder="Search honey..." aria-label="Search">
        <button type="submit" aria-label="Search">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg>
        </button>
      </form>
    </div>

    <!-- Dropdown Menu (Opens from top) -->
    <nav class="main-nav" id="mainNav" aria-label="Primary navigation">
      <ul>
        <li><a href="#home">Home</a></li>
        <li><a href="#about">About Us</a></li>
        <li><a href="#products">Our Honey</a></li>
        <li><a href="#benefits">Benefits</a></li>
        <li><a href="#contact">Contact</a></li>
      </ul>
    </nav>

  </div>
</header>