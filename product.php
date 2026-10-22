<?php
$pageTitle = "Product Details — Nahal";
include __DIR__ . '/includes/header.php';

// Demo Products Data (Top Sellers + New Arrivals)
$products = [
    // === TOP SELLERS ===
    1 => [
        'name' => 'Classic Golden Honey',
        'desc' => 'A familiar golden sweetness for breakfast, tea, and everyday enjoyment. Sourced with care and bottled to preserve its pure, natural taste.',
        'img' => 'assets/images/honey-classic.png',
        'price1' => 2500, 'old1' => 3000, // 1KG
        'price2' => 4700, 'old2' => 5500, // 2KG
        'price3' => 6500, 'old3' => 7500  // 3KG
    ],
    2 => [
        'name' => 'Wildflower Honey',
        'desc' => 'A nature-inspired choice for those who love the simple pleasure of honey. Rich in natural flavors collected from wild blooms.',
        'img' => 'assets/images/honey-wildflower.png',
        'price1' => 3200, 'old1' => 4000,
        'price2' => 6000, 'old2' => 7000,
        'price3' => 8500, 'old3' => 9500
    ],
    3 => [
        'name' => 'Premium Honey Jar',
        'desc' => 'A thoughtful addition to your kitchen or a sweet gift for someone special. Packaged beautifully to retain maximum purity.',
        'img' => 'assets/images/honey-premium.png',
        'price1' => 4500, 'old1' => 5500,
        'price2' => 8500, 'old2' => 9500,
        'price3' => 12000, 'old3' => 14000
    ],
    
    // === NEW ARRIVALS ===
    4 => [
        'name' => 'Sidr Honey',
        'desc' => 'Rich, dark and full of authentic natural flavor. A premium organic choice for honey lovers.',
        'img' => 'https://images.pexels.com/photos/1638280/pexels-photo-1638280.jpeg?auto=compress&cs=tinysrgb&w=1000', // Yahan apni image ka path dein agar local hai
        'price1' => 6000, 'old1' => 6500,
        'price2' => 11500, 'old2' => 12500,
        'price3' => 16000, 'old3' => 17500
    ],
    5 => [
        'name' => 'Acacia Honey',
        'desc' => 'Light, clear, and perfectly sweet for daily use. A pure delight for your morning routine.',
        'img' => 'https://images.unsplash.com/photo-1471943311424-646960669fbc?w=1000&q=80',
        'price1' => 3800, 'old1' => 4200,
        'price2' => 7200, 'old2' => 8000,
        'price3' => 10500, 'old3' => 11500
    ],
    6 => [
        'name' => 'Black Seed Honey',
        'desc' => 'A powerful blend of pure honey and black seeds. Carefully mixed for a unique taste.',
        'img' => 'https://images.unsplash.com/photo-1558642452-9d2a7deb7f62?w=1000&q=80',
        'price1' => 4200, 'old1' => 4800,
        'price2' => 8000, 'old2' => 9000,
        'price3' => 11500, 'old3' => 13000
    ]
];

// Get product ID from URL, default to 1
$id = isset($_GET['id']) && isset($products[$_GET['id']]) ? (int)$_GET['id'] : 1;
$p = $products[$id];

// Calculate initial discount percentage
$discount = round((($p['old1'] - $p['price1']) / $p['old1']) * 100);
?>

<main id="main-content" class="product-page">
  <div class="container">
    <!-- Breadcrumb -->
    <div class="breadcrumb">
      <a href="index.php">Home</a> / <a href="index.php#products">Our Honey</a> / <span><?php echo $p['name']; ?></span>
    </div>

    <div class="product-details-grid">
      <!-- Left: Image -->
      <div class="product-image-wrap">
        <img src="<?php echo $p['img']; ?>" alt="<?php echo $p['name']; ?>">
        <button class="zoom-btn">🔍 ZOOM</button>
      </div>

      <!-- Right: Content -->
      <div class="product-info">
        <h1 class="product-title"><?php echo $p['name']; ?></h1>
        
        <div class="product-reviews">
          <span class="stars">★★★★★</span> 
          <span>5.0 (12 Reviews)</span> | <span class="sku">SKU: NH-<?php echo $id; ?>00</span>
        </div>

        <!-- Dynamic Price -->
        <div class="product-price-large">
          <span class="current-price" id="dynamic-price">Rs. <?php echo number_format($p['price1']); ?></span>
          <span class="old-price" id="dynamic-old-price">Rs. <?php echo number_format($p['old1']); ?></span>
          <span class="discount-badge" id="dynamic-discount">-<?php echo $discount; ?>%</span>
        </div>

        <p class="product-description"><?php echo $p['desc']; ?></p>
        <p class="stock-status">🟢 In Stock & Ready to Ship</p>

        <hr class="divider">

        <!-- Weight Selection -->
        <div class="weight-selection">
          <p class="weight-label">SIZE / WEIGHT</p>
          <div class="weight-options">
            <!-- JS ke zariye price update hogi -->
            <button class="weight-btn active" data-price="<?php echo $p['price1']; ?>" data-old="<?php echo $p['old1']; ?>">1 KG</button>
            <button class="weight-btn" data-price="<?php echo $p['price2']; ?>" data-old="<?php echo $p['old2']; ?>">2 KG</button>
            <button class="weight-btn" data-price="<?php echo $p['price3']; ?>" data-old="<?php echo $p['old3']; ?>">3 KG</button>
          </div>
          <p class="low-stock">🟠 LOW STOCK — ONLY 5 LEFT</p>
        </div>

        <div class="action-buttons">
          <button class="btn btn-primary btn-add-cart">Buy Now</button>
          <button class="btn btn-ghost btn-wishlist">♡ WISHLIST</button>
        </div>
      </div>
    </div>
  </div>
</main>

<?php include __DIR__ . '/includes/footer.php'; ?>