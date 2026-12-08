*** Settings ***
Library           Browser
Library           Process
Suite Setup       Start Application
Suite Teardown    Stop Application
Test Setup        Open Application
Test Teardown     Close Browser

*** Variables ***
${BASE_URL}       http://127.0.0.1:8765
${PROJECT_ROOT}   ${CURDIR}/../../..
${SERVER_LOG}     ${TEMPDIR}${/}kivi-paperi-robot-server.log
${SERVER_PROCESS}    ${NONE}

*** Test Cases ***
Home Shows All Three Game Modes
    [Tags]    smoke    browser
    Get Title    ==    Kivi, paperi, sakset
    Get Text    css=.how-to-play    *=    Peli päättyy kolmen pisteen jälkeen kahden voiton johdolla
    Wait For Elements State    css=.mode-card[data-mode="human"]    visible
    Wait For Elements State    css=.mode-card[data-mode="ai"]    visible
    Wait For Elements State    css=.mode-card[data-mode="advanced"]    visible

Regular AI Plays A Round
    [Tags]    smoke    browser
    Click    css=.mode-card[data-mode="ai"]
    Click    css=.move-button[data-player="0"][data-move="s"]
    Wait For Round Count    1
    Get Text    css=#opponent-move-label    ==    Paperi
    Get Text    css=#player-score    ==    1
    Get Text    css=#round-message-text    *=    Kierros sinulle

Two Players Can Tie
    [Tags]    browser    multiplayer
    Click    css=.mode-card[data-mode="human"]
    Click    css=.move-button[data-player="0"][data-move="k"]
    Click    css=.move-button[data-player="1"][data-move="k"]
    Wait For Round Count    1
    Get Text    css=#draw-score    ==    1 tasapeli
    Get Text    css=#player-score    ==    0
    Get Text    css=#opponent-score    ==    0
    Get Text    css=#round-message-text    *=    Tasapeli

Learning AI Uses The Previous Move
    [Tags]    browser    learning-ai
    Click    css=.mode-card[data-mode="advanced"]
    Click    css=.move-button[data-player="0"][data-move="s"]
    Wait For Round Count    1
    Get Text    css=#opponent-move-label    ==    Kivi
    Click    css=.move-button[data-player="0"][data-move="p"]
    Wait For Round Count    2
    Get Text    css=#opponent-move-label    ==    Kivi
    Get Text    css=#player-score    ==    1
    Get Text    css=#history-count    ==    2 pelattu

Match Ends At Three Wins With Two Win Lead
    [Tags]    browser    match
    Click    css=.mode-card[data-mode="human"]
    FOR    ${round_number}    IN RANGE    1    4
        Click    css=.move-button[data-player="0"][data-move="p"]
        Click    css=.move-button[data-player="1"][data-move="k"]
        Wait For Round Count    ${round_number}
    END
    Get Text    css=#player-score    ==    3
    Get Text    css=#round-message-text    ==    Pelaaja 1 voitti ottelun!
    Wait For Elements State    css=#controls    hidden
    Click    css=#back-button
    Click    css=.mode-card[data-mode="ai"]
    Wait For Elements State    css=#controls    visible

*** Keywords ***
Start Application
    ${server}=    Start Process
    ...    uv
    ...    run
    ...    --python
    ...    3.14
    ...    python
    ...    src/index.py
    ...    cwd=${PROJECT_ROOT}
    ...    stdout=${SERVER_LOG}
    ...    stderr=STDOUT
    Set Suite Variable    ${SERVER_PROCESS}    ${server}
    Wait Until Keyword Succeeds    15 seconds    1 second    Application Should Be Ready

Stop Application
    Terminate Process    ${SERVER_PROCESS}

Open Application
    New Browser    chromium    headless=True
    New Page    ${BASE_URL}

Application Should Be Ready
    ${status}=    Evaluate
    ...    urllib.request.urlopen($BASE_URL, timeout=1).status
    ...    modules=urllib.request
    Should Be Equal As Integers    ${status}    200

Wait For Round Count
    [Arguments]    ${count}
    Wait Until Keyword Succeeds
    ...    5 seconds
    ...    200 milliseconds
    ...    Get Text
    ...    css=#history-count
    ...    ==
    ...    ${count} pelattu
