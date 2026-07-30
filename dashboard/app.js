/* ==========================================================
   Threads Vault v2
   Clean Rewrite
   ========================================================== */

"use strict";

/* ==========================================================
   CONFIG
   ========================================================== */

const CONFIG = {

    previewLength: 240,

    animation: true

};


/* ==========================================================
   GLOBAL STATE
   ========================================================== */

const state = {

    posts: [],

    visiblePosts: [],

    category: "all",

    search: "",

    sort: "newest"

};


/* ==========================================================
   CATEGORY ICONS
   ========================================================== */

const CATEGORY_ICONS = {

    "Image Prompt": "🖼",

    "Video Prompt": "🎬",

    "Design": "🎨",

    "AI Tool": "🤖",

    "Business Idea": "💼"

};


/* ==========================================================
   HELPERS
   ========================================================== */

function escapeHTML(text) {

    return String(text || "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;");

}


function truncate(text) {

    text = text || "";

    if (text.length <= CONFIG.previewLength)
        return text;

    return text.substring(0, CONFIG.previewLength) + "...";

}


function badgeHTML(categories = []) {

    if (!categories.length) {

        return `
            <span class="badge">
                📄 General
            </span>
        `;

    }

    return categories.map(cat => {

        const icon = CATEGORY_ICONS[cat] || "📄";

        return `
            <span class="badge">
                ${icon} ${escapeHTML(cat)}
            </span>
        `;

    }).join("");

}


/* ==========================================================
   API
   ========================================================== */

async function loadPosts() {

    try {

        const res = await fetch("/api/posts");

        state.posts = await res.json();

        refreshView();

    }

    catch (err) {

        console.error(err);

    }

}


async function toggleFavorite(event, id, button) {

    event.stopPropagation();

    try {

        const res = await fetch(`/api/favorite/${id}`, {

            method: "POST"

        });

        const data = await res.json();

        const post = state.posts.find(p => p.id === id);

        if (post)
            post.favorite = data.favorite;

        button.innerText =

            data.favorite

                ? "⭐"

                : "☆";

    }

    catch (err) {

        console.error(err);

    }

}


/* ==========================================================
   FILTER ENGINE
   ========================================================== */

function filterPosts() {

    let data = [...state.posts];


    /* ---------- Search ---------- */

    if (state.search) {

        const q = state.search.toLowerCase();

        data = data.filter(post =>

            (post.username || "")
                .toLowerCase()
                .includes(q)

            ||

            (post.content || "")
                .toLowerCase()
                .includes(q)

            ||

            (post.categories || [])
                .join(" ")
                .toLowerCase()
                .includes(q)

        );

    }


    /* ---------- Category ---------- */

    if (state.category === "favorites") {

        data = data.filter(post =>

            post.favorite

        );

    }

    else if (state.category !== "all") {

        data = data.filter(post =>

            (post.categories || [])

            .includes(state.category)

        );

    }


    return data;

}


/* ==========================================================
   SORT ENGINE
   ========================================================== */

function sortPosts(posts) {

    switch (state.sort) {

        case "username":

            posts.sort((a, b) =>

                (a.username || "")
                .localeCompare(b.username || "")

            );

            break;


        case "favorites":

            posts.sort((a, b) =>

                Number(b.favorite)

                -

                Number(a.favorite)

            );

            break;


        default:

            posts.sort((a, b) =>

                a.id - b.id

            );

    }

    return posts;

}


/* ==========================================================
   MAIN REFRESH
   ========================================================== */

function refreshView() {

    let data = filterPosts();

    data = sortPosts(data);

    state.visiblePosts = data;

    renderStats(data);

    renderCards(data);

}
/* ==========================================================
   STATS
   ========================================================== */

function renderStats(posts) {

    const stats = {};

    posts.forEach(post => {

        const categories = post.categories || [];

        if (categories.length === 0) {

            stats["Uncategorized"] =
                (stats["Uncategorized"] || 0) + 1;

            return;

        }

        categories.forEach(cat => {

            stats[cat] = (stats[cat] || 0) + 1;

        });

    });


    let html = `
        <div class="stat-card">
            <div class="stat-number">${posts.length}</div>
            <div class="stat-label">Posts</div>
        </div>
    `;


    Object.entries(stats)

        .sort((a, b) => b[1] - a[1])

        .forEach(([name, count]) => {

            html += `
                <div class="stat-card">

                    <div class="stat-number">
                        ${count}
                    </div>

                    <div class="stat-label">
                        ${escapeHTML(name)}
                    </div>

                </div>
            `;

        });


    document.getElementById("stats").innerHTML = html;

}



/* ==========================================================
   CARD RENDERER
   ========================================================== */

function renderCards(posts) {

    const container = document.getElementById("results");

    container.innerHTML = "";


    if (!posts.length) {

        container.innerHTML = `

            <div class="empty-state">

                <h2>No posts found</h2>

                <p>

                    Try changing category or search.

                </p>

            </div>

        `;

        return;

    }


    posts.forEach(post => {

        const card = document.createElement("div");

        card.className = "card";


        card.innerHTML = `

            ${badgeHTML(post.categories)}

            <div class="user">

                @${escapeHTML(post.username || "unknown")}

            </div>

            <div class="prompt">

                ${escapeHTML(

                    truncate(post.content)

                )}

            </div>

            <div class="card-actions">

                <button

                    class="favorite-btn"

                    onclick="toggleFavorite(event, ${post.id}, this)"

                >

                    ${post.favorite ? "⭐" : "☆"}

                </button>


                <button

                    class="copy-btn"

                >

                    Copy Prompt

                </button>


                <a

                    href="${post.url}"

                    target="_blank"

                >

                    Open Threads

                </a>

            </div>

        `;


        /* ---------- Card Click ---------- */

        card.addEventListener("click", e => {

            if (

                e.target.closest("button")

                ||

                e.target.closest("a")

            ) return;

            openModal(post);

        });


        /* ---------- Copy Button ---------- */

        card

            .querySelector(".copy-btn")

            .addEventListener("click", async e => {

                e.stopPropagation();

                await navigator.clipboard.writeText(

                    post.content || ""

                );

                const btn = e.target;

                const old = btn.innerText;

                btn.innerText = "Copied ✓";

                setTimeout(() => {

                    btn.innerText = old;

                }, 1500);

            });


        container.appendChild(card);

    });

}
/* ==========================================================
   MODAL
   ========================================================== */

function openModal(post) {

    document.getElementById("modalBadge").innerHTML =
        badgeHTML(post.categories);

    document.getElementById("modalUser").textContent =
        "@" + (post.username || "unknown");

    document.getElementById("modalPrompt").textContent =
        post.content || "";

    document.getElementById("modalThread").href =
        post.url || "#";

    document.getElementById("modalCopy").onclick = async () => {

        await navigator.clipboard.writeText(
            post.content || ""
        );

        const btn =
            document.getElementById("modalCopy");

        const old = btn.innerText;

        btn.innerText = "Copied ✓";

        setTimeout(() => {

            btn.innerText = old;

        }, 1500);

    };

    document
        .getElementById("promptModal")
        .classList
        .remove("hidden");

}



function closeModal() {

    document
        .getElementById("promptModal")
        .classList
        .add("hidden");

}



/* ==========================================================
   SEARCH
   ========================================================== */

function setupSearch() {

    const input = document.getElementById("search");

    input.addEventListener("input", function () {

        state.search = this.value;

        refreshView();

    });

}



/* ==========================================================
   SIDEBAR
   ========================================================== */

function setupSidebar() {

    document

        .querySelectorAll(".menu-item")

        .forEach(item => {

            item.addEventListener("click", () => {

                document

                    .querySelectorAll(".menu-item")

                    .forEach(i =>

                        i.classList.remove("active")

                    );

                item.classList.add("active");

                state.category =

                    item.dataset.category;

                refreshView();

            });

        });

}



/* ==========================================================
   MODAL EVENTS
   ========================================================== */

function setupModal() {

    document

        .getElementById("closeModal")

        .addEventListener(

            "click",

            closeModal

        );


    document

        .getElementById("promptModal")

        .addEventListener("click", e => {

            if (

                e.target.id === "promptModal"

            ) {

                closeModal();

            }

        });

}



/* ==========================================================
   KEYBOARD SHORTCUTS
   ========================================================== */

function setupKeyboard() {

    document.addEventListener(

        "keydown",

        e => {

            if (

                e.key === "/"

                &&

                document.activeElement.tagName !== "INPUT"

            ) {

                e.preventDefault();

                document

                    .getElementById("search")

                    .focus();

            }


            if (e.key === "Escape") {

                closeModal();

            }


            if (

                e.key.toLowerCase() === "f"

                &&

                document.activeElement.tagName !== "INPUT"

            ) {

                state.category = "favorites";

                refreshView();

            }

        }

    );

}
/* ==========================================================
   OPTIONAL SORT SELECT
   ========================================================== */

function setupSort() {

    const sort = document.getElementById("sort");

    if (!sort) return;

    sort.addEventListener("change", function () {

        state.sort = this.value;

        refreshView();

    });

}


/* ==========================================================
   LOADING STATE
   ========================================================== */

function showLoading() {

    const results = document.getElementById("results");

    if (!results) return;

    results.innerHTML = `

        <div class="loading">

            Loading Threads Vault...

        </div>

    `;

}


function showError(message) {

    const results = document.getElementById("results");

    if (!results) return;

    results.innerHTML = `

        <div class="empty-state">

            <h2>Something went wrong</h2>

            <p>${escapeHTML(message)}</p>

        </div>

    `;

}


/* ==========================================================
   APP INITIALIZATION
   ========================================================== */

async function initializeApp() {

    try {

        showLoading();

        setupSearch();

        setupSidebar();

        setupModal();

        setupKeyboard();

        setupSort();

        await loadPosts();

    }

    catch (err) {

        console.error(err);

        showError(err.message);

    }

}


/* ==========================================================
   READY
   ========================================================== */

document.addEventListener(

    "DOMContentLoaded",

    initializeApp

);
