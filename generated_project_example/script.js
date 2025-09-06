document.addEventListener('DOMContentLoaded', () => {
    // Get references to the necessary DOM elements
    const todoInput = document.getElementById('todo-input');
    const addTaskBtn = document.getElementById('add-task-btn');
    const taskList = document.getElementById('task-list');

    /**
     * Creates and adds a new task to the to-do list.
     */
    function addTask() {
        const taskText = todoInput.value.trim(); // Get the trimmed value from the input

        // If the value is not empty, create and add the new task element
        if (taskText !== '') {
            // Create a new <li> element
            const li = document.createElement('li');

            // Create a <span> to hold the task text and append it to the <li>
            const taskSpan = document.createElement('span');
            taskSpan.textContent = taskText;
            li.appendChild(taskSpan);

            // Create a "Remove" button and append it to the <li>
            const removeBtn = document.createElement('button');
            removeBtn.textContent = 'Remove';
            removeBtn.className = 'remove-btn'; // Add class for styling and event delegation
            li.appendChild(removeBtn);

            // Append the newly created <li> to the #task-list
            taskList.appendChild(li);

            // Clear the #todo-input field and focus it for the next entry
            todoInput.value = '';
            todoInput.focus();
        }
    }

    // Add a click event listener to the "Add" button that calls the addTask function
    addTaskBtn.addEventListener('click', addTask);

    // Optional: Add a keypress event listener to add the task when "Enter" is pressed
    todoInput.addEventListener('keypress', (event) => {
        if (event.key === 'Enter') {
            addTask();
        }
    });

    // Add a single click event listener to the #task-list for event delegation
    taskList.addEventListener('click', (event) => {
        const clickedElement = event.target;
        const listItem = clickedElement.closest('li'); // Get the closest <li> parent

        // If the click was outside of a list item, do nothing
        if (!listItem) {
            return;
        }

        // If the target has the class ".remove-btn", remove its parent <li> element
        if (clickedElement.classList.contains('remove-btn')) {
            listItem.remove();
        }
        // If the target is an LI or the SPAN inside it, toggle the ".completed" class
        else {
            listItem.classList.toggle('completed');
        }
    });
});
