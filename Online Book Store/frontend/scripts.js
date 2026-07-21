/* ============================================================
   scripts.js — Online Book Store (Complete)
============================================================ */

var API      = 'http://localhost:5000/api';
var IMG_BASE = 'http://localhost:5000/images/';
var cart     = [];   // [{id, title, price, qty, image}]
var currentModalBook = null;

/* ── HELPERS ─────────────────────────────────────────────── */
function getUser()  { var u = localStorage.getItem('bs_user'); return u ? JSON.parse(u) : null; }
function setUser(u) { localStorage.setItem('bs_user', JSON.stringify(u)); }

function getCart()  { var c = localStorage.getItem('bs_cart'); return c ? JSON.parse(c) : []; }
function saveCart(c){ localStorage.setItem('bs_cart', JSON.stringify(c)); }

function logout() {
    localStorage.removeItem('bs_user');
    window.location.href = 'index.html';
}

/* ── SIDEBAR ─────────────────────────────────────────────── */
function openSidebar()  { $('#userSidebar, #sidebarOverlay').addClass('open'); }
function closeSidebar() { $('#userSidebar, #sidebarOverlay').removeClass('open'); }

function updateNav() {
    var user = getUser();
    if (user) {
        var initials = user.fullname.charAt(0).toUpperCase();
        $('#guestNav').hide();
        $('#userNav').show();
        $('#navUserInitial').text(initials);
        $('#sidebarAvatar').text(initials);
        $('#sidebarName').text(user.fullname);
        $('#sidebarEmail').text(user.email);
        $('#sidebarRole').text(user.is_admin ? 'Admin' : 'User')
            .removeClass('bg-primary bg-danger')
            .addClass(user.is_admin ? 'bg-danger' : 'bg-primary');
        if (user.is_admin) {
            $('#sidebarAdminLink').show();
        }
        // hide hero guest buttons if on index
        $('#heroGuestBtns').hide();
        $('#heroBrowseBtn').show();
        $('#ctaSection').hide();
    } else {
        $('#guestNav').show();
        $('#userNav').hide();
        $('#heroGuestBtns').show();
        $('#heroBrowseBtn').hide();
    }
}

/* ── CART ────────────────────────────────────────────────── */
function openCart()  { $('#cartDrawer, #cartOverlay').addClass('open'); renderCart(); }
function closeCart() { $('#cartDrawer, #cartOverlay').removeClass('open'); }

function addToCart(book) {
    var c = getCart();
    var existing = c.find(function(i){ return i.id === book.id; });
    if (existing) {
        existing.qty++;
    } else {
        c.push({ id: book.id, title: book.title, price: book.price, qty: 1, image: book.image });
    }
    saveCart(c);
    updateCartCount();
    // brief flash on cart icon
    $('#cartFloat').addClass('cart-pop');
    setTimeout(function(){ $('#cartFloat').removeClass('cart-pop'); }, 300);
}

function addToCartFromModal() {
    if (!currentModalBook) return;
    addToCart(currentModalBook);
    $('#bookModal').modal('hide');
}

function removeFromCart(id) {
    var c = getCart().filter(function(i){ return i.id !== id; });
    saveCart(c);
    updateCartCount();
    renderCart();
}

function updateCartCount() {
    var c     = getCart();
    var total = c.reduce(function(s, i){ return s + i.qty; }, 0);
    $('#cartCount').text(total);
    if (total > 0) { $('#cartFloat').show(); } else { $('#cartFloat').hide(); }
}

function renderCart() {
    var c = getCart();
    var $items = $('#cartItems');
    $items.empty();
    if (!c.length) {
        $items.html('<p class="text-center text-muted py-4">Your cart is empty.</p>');
        $('#cartTotal').text('PKR 0');
        return;
    }
    var total = 0;
    c.forEach(function(item) {
        total += item.price * item.qty;
        var imgSrc = item.image ? IMG_BASE + item.image : '📖';
        $items.append(
            '<div class="cart-item">' +
                '<img src="' + IMG_BASE + (item.image||'') + '" class="cart-item-img" ' +
                    'onerror="this.style.display=\'none\'" alt="">' +
                '<div class="cart-item-info">' +
                    '<div class="fw-semibold small">' + item.title + '</div>' +
                    '<div class="text-muted small">PKR ' + item.price + ' × ' + item.qty + '</div>' +
                '</div>' +
                '<button class="btn-close btn-sm ms-auto" onclick="removeFromCart(' + item.id + ')"></button>' +
            '</div>'
        );
    });
    $('#cartTotal').text('PKR ' + total.toLocaleString());
}

function checkout() {
    var c = getCart();
    if (!c.length) { alert('Your cart is empty!'); return; }
    var total = c.reduce(function(s, i){ return s + i.price * i.qty; }, 0);
    alert('✅ Order placed successfully!\n\nTotal: PKR ' + total.toLocaleString() + '\n\nThank you for shopping with us!');
    saveCart([]);
    updateCartCount();
    closeCart();
}

/* ── BOOKS PAGE ──────────────────────────────────────────── */
var allBooks    = [];
var activeGenre = 'All';

function loadBooks() {
    $.ajax({
        url: API + '/books', method: 'GET',
        success: function(data) {
            allBooks = data;
            populateAuthorFilter(data);
            renderBooks(data);
        },
        error: function() {
            $('#booksGrid').html('<div class="col-12 text-center text-muted py-5">Could not load books. Is the API running?</div>');
        }
    });
}

function populateAuthorFilter(books) {
    var authors = [...new Set(books.map(function(b){ return b.author; }))].sort();
    var $sel = $('#authorFilter');
    $sel.find('option:not(:first)').remove();
    authors.forEach(function(a){
        $sel.append('<option value="' + a + '">' + a + '</option>');
    });
}

function getFilteredBooks() {
    var q      = ($('#bookSearchInput').val()||'').toLowerCase().trim();
    var genre  = $('#genreFilter').val() || 'All';
    var author = $('#authorFilter').val() || 'All';
    return allBooks.filter(function(b) {
        var matchSearch = !q || b.title.toLowerCase().includes(q) || b.author.toLowerCase().includes(q);
        var matchGenre  = genre  === 'All' || b.genre  === genre;
        var matchAuthor = author === 'All' || b.author === author;
        return matchSearch && matchGenre && matchAuthor;
    });
}

function renderBooks(books) {
    var $grid = $('#booksGrid');
    $grid.empty();
    $('#resultsCount').text(books.length + ' book' + (books.length === 1 ? '' : 's') + ' found');
    if (!books.length) {
        $grid.html('<div class="col-12 text-center py-5 text-muted"><h5>No books found</h5><p>Try a different search or filter.</p></div>');
        return;
    }
    books.forEach(function(book) {
        var imgSrc = book.image ? IMG_BASE + book.image : '';
        var imgHtml = imgSrc
            ? '<img src="' + imgSrc + '" class="book-card-img" alt="' + book.title + '" onerror="this.parentElement.innerHTML=\'<div class=&quot;book-card-placeholder&quot;>📖</div>\'">'
            : '<div class="book-card-placeholder">📖</div>';
        $grid.append(
            '<div class="col-6 col-sm-4 col-md-3 col-lg-2">' +
                '<div class="book-card" onclick="openBookModal(' + book.id + ')" role="button">' +
                    '<div class="book-card-img-wrap">' + imgHtml + '</div>' +
                    '<div class="book-card-body">' +
                        '<span class="genre-badge mb-1">' + book.genre + '</span>' +
                        '<h6 class="book-card-title">' + book.title + '</h6>' +
                        '<p class="book-card-author">by ' + book.author + '</p>' +
                        '<p class="catalog-price fw-bold mb-0">PKR ' + book.price + '</p>' +
                    '</div>' +
                '</div>' +
            '</div>'
        );
    });
}

function openBookModal(id) {
    var book = allBooks.find(function(b){ return b.id === id; });
    if (!book) return;
    currentModalBook = book;
    var imgSrc = book.image ? IMG_BASE + book.image : '';
    $('#modalBookImg').attr('src', imgSrc).attr('alt', book.title);
    if (!imgSrc) $('#modalBookImg').hide(); else $('#modalBookImg').show();
    $('#modalGenre').text(book.genre);
    $('#modalTitle').text(book.title);
    $('#modalAuthor').text('by ' + book.author);
    $('#modalDesc').text(book.description || 'No description available.');
    $('#modalPrice').text('PKR ' + book.price);
    var modal = new bootstrap.Modal(document.getElementById('bookModal'));
    modal.show();
}

function clearFilters() {
    $('#bookSearchInput').val('');
    $('#genreFilter').val('All');
    $('#authorFilter').val('All');
    activeGenre = 'All';
    $('.genre-btn').removeClass('btn-primary').addClass('btn-outline-primary');
    $('.genre-btn[data-genre="All"]').removeClass('btn-outline-primary').addClass('btn-primary');
    renderBooks(allBooks);
}

/* ── ADMIN PAGE ──────────────────────────────────────────── */
var editingId   = -1;
var imgB64Cache = '';

function loadAdminBooks() {
    $.ajax({
        url: API + '/books', method: 'GET',
        success: function(books) {
            var $tbody = $('#adminBookTable tbody');
            $tbody.empty();
            $('#bookCount').text(books.length + ' books');
            books.forEach(function(b) {
                var imgSrc = b.image ? IMG_BASE + b.image : '';
                var imgCell = imgSrc
                    ? '<img src="' + imgSrc + '" style="height:50px;width:40px;object-fit:cover;border-radius:4px;" onerror="this.style.display=\'none\'">'
                    : '<span class="text-muted">—</span>';
                $tbody.append(
                    '<tr>' +
                        '<td>' + imgCell + '</td>' +
                        '<td><strong>' + b.title + '</strong></td>' +
                        '<td>' + b.author + '</td>' +
                        '<td><span class="genre-badge">' + b.genre + '</span></td>' +
                        '<td>PKR ' + b.price + '</td>' +
                        '<td>' +
                            '<button class="btn btn-sm btn-warning me-1 edit-book-btn" data-id="' + b.id + '">✏️ Edit</button>' +
                            '<button class="btn btn-sm btn-danger delete-book-btn" data-id="' + b.id + '">🗑️ Delete</button>' +
                        '</td>' +
                    '</tr>'
                );
            });
        }
    });
}

/* ── MAIN DOCUMENT READY ─────────────────────────────────── */
$(document).ready(function () {

    /* fade in */
    $('main').hide().fadeIn(500);

    /* update nav on every page */
    updateNav();

    /* cart count on every page */
    updateCartCount();

    /* password eye toggle */
    $('input[type="password"]').each(function () {
        var $input   = $(this);
        var targetId = $input.attr('id');
        $input.wrap('<div class="input-group"></div>');
        $('<button type="button" class="btn btn-outline-secondary toggle-password px-2" data-target="#' + targetId + '">👁</button>').insertAfter($input);
    });
    $(document).on('click', '.toggle-password', function () {
        var $f = $($(this).data('target'));
        var t  = $f.attr('type') === 'password';
        $f.attr('type', t ? 'text' : 'password');
        $(this).text(t ? '🙈' : '👁');
    });

    /* ── INDEX PAGE ── */
    if ($('#heroGuestBtns').length) {
        updateNav(); // already done above, handles show/hide
    }

    /* ── BOOKS PAGE ── */
    if ($('#booksGrid').length) {
        loadBooks();

        $('#bookSearchInput').on('input', function () { renderBooks(getFilteredBooks()); });
        $('#genreFilter').on('change', function () {
            activeGenre = $(this).val();
            $('.genre-btn').removeClass('btn-primary').addClass('btn-outline-primary');
            $('.genre-btn[data-genre="' + activeGenre + '"]').removeClass('btn-outline-primary').addClass('btn-primary');
            renderBooks(getFilteredBooks());
        });
        $('#authorFilter').on('change', function () { renderBooks(getFilteredBooks()); });

        $(document).on('click', '.genre-btn', function () {
            activeGenre = $(this).data('genre');
            $('#genreFilter').val(activeGenre);
            $('.genre-btn').removeClass('btn-primary').addClass('btn-outline-primary');
            $(this).removeClass('btn-outline-primary').addClass('btn-primary');
            renderBooks(getFilteredBooks());
        });
    }

    /* ── ADMIN PAGE ── */
    if ($('#adminBookTable').length) {
        var user = getUser();
        if (!user || user.is_admin !== 1) {
            $('#adminContent').hide();
            $('#adminGuard').show();
        } else {
            loadAdminBooks();

            // image preview
            $('#bookImageFile').on('change', function () {
                var file = this.files[0];
                if (!file) return;
                var reader = new FileReader();
                reader.onload = function(e) {
                    imgB64Cache = e.target.result;
                    $('#imagePreview').attr('src', imgB64Cache);
                    $('#imagePreviewWrap').show();
                };
                reader.readAsDataURL(file);
            });

            $('#bookForm').on('submit', function (e) {
                e.preventDefault();
                var bookData = {
                    title:       $('#bookTitle').val().trim(),
                    author:      $('#bookAuthor').val().trim(),
                    genre:       $('#bookGenre').val(),
                    price:       parseFloat($('#bookPrice').val()),
                    description: $('#bookDesc').val().trim(),
                    image_b64:   imgB64Cache
                };
                var url    = editingId === -1 ? API + '/books' : API + '/books/' + editingId;
                var method = editingId === -1 ? 'POST' : 'PUT';
                $.ajax({
                    url: url, method: method, contentType: 'application/json',
                    data: JSON.stringify(bookData),
                    success: function () {
                        loadAdminBooks();
                        $('#bookForm')[0].reset();
                        imgB64Cache = '';
                        $('#imagePreviewWrap').hide();
                        editingId = -1;
                        $('#bookFormTitle').text('➕ Add New Book');
                        $('#bookSubmitBtn').text('➕ Add Book');
                        $('#adminMsg').addClass('success-msg').removeClass('error-msg')
                            .text(method === 'POST' ? '✅ Book added successfully!' : '✅ Book updated!').show();
                        setTimeout(function(){ $('#adminMsg').fadeOut(); }, 2500);
                    },
                    error: function(xhr) {
                        var err = (xhr.responseJSON && xhr.responseJSON.error) ? xhr.responseJSON.error : 'Error saving book.';
                        $('#adminMsg').addClass('error-msg').removeClass('success-msg').text(err).show();
                    }
                });
            });

            $(document).on('click', '.edit-book-btn', function () {
                var id = $(this).data('id');
                $.ajax({
                    url: API + '/books/' + id, method: 'GET',
                    success: function (b) {
                        editingId = b.id;
                        $('#bookTitle').val(b.title);
                        $('#bookAuthor').val(b.author);
                        $('#bookGenre').val(b.genre);
                        $('#bookPrice').val(b.price);
                        $('#bookDesc').val(b.description);
                        if (b.image) {
                            $('#imagePreview').attr('src', IMG_BASE + b.image);
                            $('#imagePreviewWrap').show();
                        }
                        imgB64Cache = '';
                        $('#bookFormTitle').text('✏️ Edit Book: ' + b.title);
                        $('#bookSubmitBtn').text('💾 Save Changes');
                        $('html,body').animate({ scrollTop: $('#bookForm').offset().top - 80 }, 400);
                    }
                });
            });

            $(document).on('click', '.delete-book-btn', function () {
                if (!confirm('Delete this book permanently?')) return;
                var id = $(this).data('id');
                $.ajax({
                    url: API + '/books/' + id, method: 'DELETE',
                    success: function () {
                        loadAdminBooks();
                        $('#adminMsg').addClass('success-msg').removeClass('error-msg').text('🗑️ Book deleted.').show();
                        setTimeout(function(){ $('#adminMsg').fadeOut(); }, 2000);
                    }
                });
            });

            $('#cancelEditBtn').on('click', function () {
                editingId = -1;
                $('#bookForm')[0].reset();
                imgB64Cache = '';
                $('#imagePreviewWrap').hide();
                $('#bookFormTitle').text('➕ Add New Book');
                $('#bookSubmitBtn').text('➕ Add Book');
            });
        }
    }

    /* ── LOGIN FORM ── */
    $('#loginForm').on('submit', function (e) {
        e.preventDefault();
        var username = $('#username').val().trim();
        var email    = $('#email').val().trim();
        var password = $('#password').val();
        var emailOk  = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
        var $msg     = $('#loginMsg');
        var err      = '';
        if (!username)                { err = 'Username is required.'; }
        else if (!emailOk)            { err = 'Please enter a valid email address.'; }
        else if (password.length < 6) { err = 'Password must be at least 6 characters.'; }
        if (err) {
            $msg.removeClass('success-msg').addClass('error-msg').text(err).fadeIn(200);
            return;
        }
        $.ajax({
            url: API + '/login', method: 'POST', contentType: 'application/json',
            data: JSON.stringify({ email: email, password: password }),
            success: function (res) {
                setUser(res.user);
                $msg.removeClass('error-msg').addClass('success-msg')
                    .text('Welcome, ' + res.user.fullname + '! Redirecting…').fadeIn(200);
                setTimeout(function () {
                    window.location.href = res.user.is_admin ? 'admin.html' : 'books.html';
                }, 900);
            },
            error: function (xhr) {
                var errMsg = (xhr.responseJSON && xhr.responseJSON.error) ? xhr.responseJSON.error : 'Login failed.';
                $msg.removeClass('success-msg').addClass('error-msg').text(errMsg).fadeIn(200);
            }
        });
    });

    /* ── SIGNUP FORM ── */
    $('#signupForm').on('submit', function (e) {
        e.preventDefault();
        var valid = true;
        $('.field-error').text('').hide();
        var fullName = $('#fullName').val().trim();
        var email    = $('#signupEmail').val().trim();
        var password = $('#signupPassword').val();
        var gender   = $('input[name="gender"]:checked').val();
        if (!fullName) { $('#fullNameError').text('Full name is required.').show(); valid = false; }
        if (!email || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) { $('#signupEmailError').text('Enter a valid email.').show(); valid = false; }
        if (password.length < 8) { $('#signupPasswordError').text('Password must be at least 8 characters.').show(); valid = false; }
        if (!gender) { $('#genderError').text('Please select a gender.').show(); valid = false; }
        if (!valid) return;
        $.ajax({
            url: API + '/register', method: 'POST', contentType: 'application/json',
            data: JSON.stringify({ fullname: fullName, email: email, password: password, gender: gender }),
            success: function () {
                $('#signupMsg').removeClass('error-msg').addClass('success-msg')
                    .text('Account created! Redirecting to login…').fadeIn(200);
                setTimeout(function () { window.location.href = 'login.html'; }, 1200);
            },
            error: function (xhr) {
                var errMsg = (xhr.responseJSON && xhr.responseJSON.error) ? xhr.responseJSON.error : 'Registration failed.';
                $('#signupMsg').removeClass('success-msg').addClass('error-msg').text(errMsg).fadeIn(200);
            }
        });
    });

    /* ── CONTACT FORM ── */
    $('#subscribe').on('change', function () {
        $('#subscribeTooltip')[$(this).is(':checked') ? 'fadeIn' : 'fadeOut'](300);
    });
    $('#contactForm').on('submit', function (e) {
        e.preventDefault();
        var name    = $('#contactName').val().trim();
        var email   = $('#contactEmail').val().trim();
        var message = $('#contactMessage').val().trim();
        var emailOk = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
        var $msg    = $('#contactMsg');
        var err     = '';
        if (!name)         { err = 'Name is required.'; }
        else if (!emailOk) { err = 'Please enter a valid email address.'; }
        else if (!message) { err = 'Message cannot be empty.'; }
        if (err) {
            $msg.removeClass('success-msg').addClass('error-msg').text(err).fadeIn(200);
        } else {
            $msg.removeClass('error-msg').addClass('success-msg').text('✅ Message sent successfully!').fadeIn(200);
            this.reset();
            $('#subscribeTooltip').fadeOut(200);
        }
    });

});
