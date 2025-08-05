### Business Requirements Document (BRD)

## Project Title:

Shopping Cart Web Application

---

### 1. **Business Objective**

The purpose of this project is to design and develop a Shopping Cart Web Application that allows users to browse products, add them to a virtual shopping cart, and proceed with a checkout process to purchase those products online. The platform should support user registration, product browsing, inventory management, secure payment processing, and order management.

---

### 2. **Scope of the Application**

#### 2.1 **In Scope**

- Web-based shopping cart application
- User authentication (registration/login)
- Product listing and search
- Product detail page
- Add/update/remove items in cart
- Checkout flow
- Order confirmation and summary
- Admin dashboard (basic version)
- Payment gateway integration (simulated for MVP)

#### 2.2 **Out of Scope**

- Mobile app version
- Integration with third-party logistics or shipping APIs
- Advanced analytics and AI recommendations
- Multilingual/multicurrency support

---

### 3. **Actors and Users**

- **Guest Users**: Can browse products, search, view product details.
- **Registered Users**: Can manage cart, checkout, view order history.
- **Admin Users**: Can manage product catalog, inventory, view orders.

---

### 4. **Functional Requirements**

#### 4.1 **User Management**

- FR-1.0: Users can register using email, password, and basic profile info.
- FR-1.1: Users can login/logout using credentials.
- FR-1.2: Users can update profile and password.
- FR-1.3: Forgot password with email-based reset.

#### 4.2 **Product Catalog**

- FR-2.0: Admins can create, read, update, delete (CRUD) products.
- FR-2.1: Each product includes name, description, image, price, SKU, category, and stock.
- FR-2.2: Users can view list of products in a paginated grid.
- FR-2.3: Users can filter products by category, price range.
- FR-2.4: Users can search for products by name/keyword.

#### 4.3 **Product Details**

- FR-3.0: Clicking a product shows its full details.
- FR-3.1: Includes price, availability, image gallery, description, SKU, and quantity selector.

#### 4.4 **Shopping Cart**

- FR-4.0: Logged-in users can add items to their shopping cart.
- FR-4.1: Cart persists across sessions for logged-in users.
- FR-4.2: Guest carts are stored temporarily in local/session storage.
- FR-4.3: Users can update quantities or remove items.
- FR-4.4: Cart page shows subtotal, tax estimate, and total.

#### 4.5 **Checkout**

- FR-5.0: Users can proceed to checkout with valid cart items.
- FR-5.1: Users must provide or select a shipping address.
- FR-5.2: Users select a payment method (simulated).
- FR-5.3: Order confirmation with unique order ID, summary, and estimated delivery date.
- FR-5.4: An order confirmation email is sent to user.

#### 4.6 **Order Management**

- FR-6.0: Users can view their order history.
- FR-6.1: Admins can view all orders with status.
- FR-6.2: Each order has statuses: "Pending", "Processing", "Shipped", "Delivered", "Cancelled".

#### 4.7 **Inventory Management**

- FR-7.0: Admin can update stock quantity for each product.
- FR-7.1: Stock quantity is reduced upon successful order.
- FR-7.2: Out-of-stock products are not available for checkout.

#### 4.8 **Admin Dashboard**

- FR-8.0: Admin login with separate role.
- FR-8.1: View list of products with stock and edit options.
- FR-8.2: View orders by status, customer, and date.
- FR-8.3: Create/edit/delete product entries.

---

### 5. **Non-Functional Requirements**

#### 5.1 Performance

- NFR-1: The website should load within 3 seconds.
- NFR-2: Should support 500 concurrent users.

#### 5.2 Usability

- NFR-3: Intuitive, mobile-responsive UI.
- NFR-4: Tooltips for form fields, validations on inputs.

#### 5.3 Security

- NFR-5: Passwords must be hashed using bcrypt or equivalent.
- NFR-6: All user data should be transmitted over HTTPS.
- NFR-7: Admin dashboard protected with role-based access.

#### 5.4 Scalability

- NFR-8: Application should be modular to allow future features like coupons, shipping integration, etc.

#### 5.5 Maintainability

- NFR-9: Source code should follow best practices and be documented.
- NFR-10: Use of version control (Git) and branching strategy.

#### 5.6 Availability

- NFR-11: 99.5% uptime SLA.
- NFR-12: Scheduled backups every 24 hours.

---

### 6. **Assumptions**

- Payment processing is simulated (e.g., mock service).
- Shipping is assumed to be flat-rate and internal to the system.
- Admins are manually assigned; no role delegation module is needed.
