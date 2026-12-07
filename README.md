## MiniLibX (MLX) vs Pygame – Function Equivalents

## 1. Window Management

| MiniLibX (MLX) | Pygame | Description |
|---|---|---|
| `mlx_init()` | `pygame.init()` | Initialize the graphics library |
| `mlx_new_window()` | `pygame.display.set_mode()` | Create a window |
| `mlx_destroy_window()` | `pygame.display.quit()` | Close the display |
| `mlx_clear_window()` | `screen.fill()` | Clear the window |
| `mlx_loop()` | `while running:` | Start the main game loop |

## 2. Drawing and Rendering

| MiniLibX (MLX) | Pygame | Description |
|---|---|---|
| `mlx_pixel_put()` | `screen.set_at()` | Draw a pixel |
| `mlx_string_put()` | `font.render()` + `screen.blit()` | Display text |
| `mlx_new_image()` | `pygame.Surface()` | Create an image surface |
| `mlx_put_image_to_window()` | `screen.blit()` | Display an image |
| `mlx_xpm_file_to_image()` | `pygame.image.load()` | Load an image |
| `mlx_destroy_image()` | `del surface` / garbage collection | Release an image reference |

## 3. Keyboard and Event Handling

| MiniLibX (MLX) | Pygame | Description |
|---|---|---|
| `mlx_key_hook()` | `pygame.KEYDOWN` / `pygame.KEYUP` | Handle keyboard input |
| `mlx_mouse_hook()` | `pygame.MOUSEBUTTONDOWN` | Handle mouse clicks |
| `mlx_loop_hook()` | Main loop update function | Execute logic every frame |
| `mlx_hook()` | `pygame.event.get()` | Handle window events |
| Window close event hook | `pygame.QUIT` | Handle window closing |

## 4. Timing and Synchronization

| MiniLibX (MLX) | Pygame | Description |
|---|---|---|
| `mlx_do_sync()` | `pygame.display.flip()` | Synchronize/update display |
| Loop timing | `pygame.time.Clock()` | Control frame rate |
| Custom time measurement | `pygame.time.get_ticks()` | Get elapsed milliseconds |

## 5. Pac-Man Game Operations

| Operation | Pygame | MiniLibX (MLX) |
|---|---|---|
| Draw Pac-Man | `pygame.draw.circle()` / `screen.blit()` | `mlx_put_image_to_window()` |
| Draw walls | `pygame.draw.rect()` | `mlx_put_image_to_window()` / `mlx_pixel_put()` |
| Draw ghosts | `screen.blit()` | `mlx_put_image_to_window()` |
| Draw pac-gums | `pygame.draw.circle()` | `mlx_put_image_to_window()` / `mlx_pixel_put()` |
| Move Pac-Man | Update coordinates | Update coordinates |
| Detect arrow keys | `pygame.KEYDOWN` | `mlx_key_hook()` / `mlx_hook()` |
| Animate sprites | `pygame.sprite` / image frames | Change displayed image in loop hook |
| Display score | `font.render()` | `mlx_string_put()` |
| Control game speed | `pygame.time.Clock().tick()` | Time measurement in loop hook |

## 6. Important Differences

### Main Loop

**Pygame:**
```python
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    update()
    render()
    pygame.display.flip()
```

**MLX:**
```python
mlx.mlx_key_hook(win, handle_key, game)
mlx.mlx_loop_hook(mlx_ptr, update_game, game)
mlx.mlx_loop(mlx_ptr)
```

### Loading and Displaying Images

**Pygame:**
```python
image = pygame.image.load("pacman.png")
screen.blit(image, (x, y))
```

**MLX:**
```python
image = mlx.mlx_xpm_file_to_image(
    mlx_ptr, "pacman.xpm"
)

mlx.mlx_put_image_to_window(
    mlx_ptr, win, image, x, y
)
```

### Keyboard Input

**Pygame:**
```python
if event.type == pygame.KEYDOWN:
    if event.key == pygame.K_LEFT:
        move_left()
```

**MLX:**
```python
def handle_key(keycode, game):
    if keycode == 65361:
        move_left()
```

---

## 7. Notes

- Pygame provides higher-level functionality, such as sprite groups, collision detection and font management.
- MLX requires more manual implementation for many of these operations.
- `pygame.display.flip()` updates the display; it is not an exact equivalent of `mlx_do_sync()`.
- MLX hooks and Pygame event processing follow different architectures.
- The exact MLX function names and signatures may differ depending on the Python MiniLibX binding being used. the pygame implementation

