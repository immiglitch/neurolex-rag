function wizvilleCookiesManager(action, cookieName, value = null) {
  function wizvilleSetCookie(cname, cvalue, exdays) {
    const d = new Date();
    d.setTime(d.getTime() + (exdays * 24 * 60 * 60 * 1000));
    const expires = "expires="+d.toUTCString();
    document.cookie = cname + "=" + cvalue + ";" + expires + ";path=/";
  }

  function wizvilleGetCookie(cname) {
    const name = cname + "=";
    const ca = document.cookie.split(';');
    for(var i = 0; i < ca.length; i++) {
      let c = ca[i];
      while (c.charAt(0) == ' ') {
        c = c.substring(1);
      }
      if (c.indexOf(name) == 0) {
        return c.substring(name.length, c.length);
      }
    }
    return "";
  }

  function wizvilleDeleteCookie(cname) {
    wizvilleSetCookie(cname, '', -1);
  }

  const cookiePrefix = "wizville_cookie_";
  const cookieSessionStartName = cookiePrefix + "session_start_at";
  const cookiePageCounterName = cookiePrefix + "page_count";
  const cookieFirstVisitName = cookiePrefix + "first_visit";
  const cookiePageLoadName = cookiePrefix + "page_load";
  const cookieExpireDays = 1;

  if (action == 'get') {
    if (cookieName === 'session_start_at') {
      return wizvilleGetCookie(cookieSessionStartName);
    } else if (cookieName === 'page_count') {
      if (wizvilleGetCookie(cookiePageCounterName) === "")
        return 0;
      return parseInt(wizvilleGetCookie(cookiePageCounterName));
    } else if (cookieName === 'first_visit') {
      return wizvilleGetCookie(cookieFirstVisitName);
    } else if (cookieName === 'page_load') {
      return wizvilleGetCookie(cookiePageLoadName);
    }
  } else if (action == 'set') {
    if (cookieName === 'session_start_at') {
      wizvilleSetCookie(cookieSessionStartName, value, cookieExpireDays);
    } else if (cookieName === 'page_count') {
      wizvilleSetCookie(cookiePageCounterName, value, cookieExpireDays);
    } else if (cookieName === 'first_visit') {
      wizvilleSetCookie(cookieFirstVisitName, value, cookieExpireDays);
    } else if (cookieName === 'page_load') {
      wizvilleSetCookie(cookiePageLoadName, value, cookieExpireDays);
    }
  } else if (action == 'del') {
    if (cookieName === 'session_start_at') {
      wizvilleDeleteCookie(cookieSessionStartName);
    } else if (cookieName === 'page_count') {
      wizvilleDeleteCookie(cookiePageCounterName);
    } else if (cookieName === 'first_visit') {
      wizvilleDeleteCookie(cookieFirstVisitName);
    }  else if (cookieName === 'page_load') {
      wizvilleDeleteCookie(cookiePageLoadName);
    } else if (cookieName === 'all') {
      const cookieNames = [ 'session_start_at', 'page_count', 'first_visit', 'page_load' ];

      cookieNames.forEach(function(cname) {
        wizvilleCookiesManager('del', cname);
      });
    }
  }

  return null;
}

function checkUrl(parsing, input) {
  if (parsing === 'equals') {
    return window.location.toString() === (input);
  } else {
    return window.location.toString()[parsing](input);
  }
}

function checkDevice(device) {
  let check = 'desktop';

  if (/Android|Mobile|webOS|iPhone|iPod|BlackBerry|BB|PlayBook|IEMobile|Windows Phone|Kindle|Silk|Opera Mini/i.test(navigator.userAgent)) {
    check = 'mobile'
  }

  return (check === device);
}

function checkBrowser(browsersList) {
  browsersList = browsersList.split(', ');
  for (i = 0 ; i < browsersList.length ; i++) {
    if (navigator.userAgent.indexOf(browsersList[i]) > -1) {
      return true;
    }
  }
  return false;
}

function checkLanguage(language) {
  const lang = navigator.userLanguage || navigator.language;

  if (lang !== undefined)
    return lang.startsWith(language);

  return false;
}

function checkDelay(condition, delayBeforeExecution, prospectParams) {
  let firtVisitDate = wizvilleCookiesManager('get', 'first_visit', '0');
  let pageLoadDate = wizvilleCookiesManager('get', 'page_load', '0');

  /* delays in seconds */
  function execAfterDelayCondition(delayStart, delayBeforeExecution, prospectParams) {
    const delayLeftBeforeExecution = delayBeforeExecution - delayStart;

    if (delayLeftBeforeExecution > 0) {
      setTimeout(parseScenarios, delayLeftBeforeExecution * 1000, prospectParams);
    } else {
      return true;
    }

    return false;
  }

  if (condition === 'from_website_open' && firtVisitDate) {
    const delaySinceFirstVisit = (Date.now() - parseInt(firtVisitDate)) / 1000;
    return execAfterDelayCondition(delaySinceFirstVisit, delayBeforeExecution, prospectParams);
  } else if (condition === 'from_page_open' && pageLoadDate) {
    const delaySincePageLoad = (Date.now() - parseInt(pageLoadDate)) / 1000;
    return execAfterDelayCondition(delaySincePageLoad, delayBeforeExecution, prospectParams);
  }

  return false;
}

function checkCondition(condition_type, condition, input_value, prospectParams) {
  if (condition_type === "url") {
    return checkUrl(condition, input_value);
  } else if (condition_type === "device") {
    return checkDevice(condition);
  } else if (condition_type === "browser") {
    return checkBrowser(condition);
  } else if (condition_type === "language") {
    return checkLanguage(condition);
  } else if (condition_type === "delay") {
    return checkDelay(condition, input_value, prospectParams);
  }
  return false;
}

function getTriggeredConditionIds(scenario, prospectParams) {
  if (!scenario.active && !window.location.href.match(/wiztest/))
    return null;
  if (scenario["trigger_conditions"].length === 0)
    return "no_condition";

  let triggeredConditionIds = [ ]
  for (var index in scenario["trigger_conditions"]) {
    const triggerConditionId = scenario["trigger_conditions"][index]["id"];
    const condition_type = scenario["trigger_conditions"][index]["condition_type"];
    const condition = scenario["trigger_conditions"][index]["condition"];
    const input_value =  scenario["trigger_conditions"][index]["input_value"];
    const shouldDisplay = checkCondition(condition_type, condition, input_value, prospectParams);

    if (shouldDisplay !== !!scenario["trigger_conditions"][index]["trigger_type"])
      return null;
    else if (triggerConditionId !== undefined)
      triggeredConditionIds.push(triggerConditionId);
  }

  return triggeredConditionIds.join(',');
}

function setSurveyParams(prospectParams, metadatas, triggeredConditionIds, scenarioId, source, is_demo, is_new_voter) {

  let surveyParams = {
    'source': source,
    'scenario': scenarioId,
    'website_url': encodeURIComponent(window.location.toString()),
    'page_title': encodeURIComponent(window.document.title),
    'triggered_condition_ids': encodeURIComponent(triggeredConditionIds),
    'session_start_at': wizvilleCookiesManager('get', 'session_start_at', scenarioId),
    'page_count': wizvilleCookiesManager('get', 'page_count', scenarioId)
  };

  if (is_demo === true) {
    surveyParams["demo"] = true
  }
  if (is_new_voter === true) {
    surveyParams["new_voter"] = true
  }

  if (metadatas !== undefined) {
    for ( paramName in metadatas ) {
      const customFieldName = metadatas[paramName].field_name;
      surveyParams[paramName] = prospectParams[customFieldName] || metadatas[paramName].default_value;
    }
  }

  return surveyParams;
}

function formatSurveyParams(surveyParams) {
  let formattedSurveyParams = '';

  for ( name in surveyParams ) {
    formattedSurveyParams += '&' + name + '=' + surveyParams[name];
  };

  return formattedSurveyParams;
}

function fadeOut(el, opacity){
  el.style.opacity = opacity;

  (function fade() {
    if ((el.style.opacity -= 0.1) === 0 ||
      window.navigator.userAgent.indexOf("iPhone") ) {
      el.style.visibility = "hidden";
    } else {
      requestAnimationFrame(fade);
      }
  })();
};

function closeModal() {
  const wizLayer = document.getElementById("wizville_layer");
  const wizModal = document.getElementById("wizville_modal");

  fadeOut(wizLayer, 0.8);
  fadeOut(wizModal, 1);
  wizModal.style.zIndex = -1;

  return true;
}

function closePushOverlay() {
  const wizPushOverlay = document.getElementById("wizville_push_overlay");

  fadeOut(wizPushOverlay, 1);

  return true;
}


function handleIframeMessage(scenario_button_type, scenario_hide_legal_mentions) {

  window.addEventListener('message', function(event) {
    const pushOverlay = document.getElementById('wizville_push_overlay');
    const wizLayer = document.getElementById("wizville_layer");
    const wizModal = document.getElementById("wizville_modal");
    const iframe = document.getElementById('surveyFrame');
    const survey_url = "https://survey.wizville.fr"

    if (event.origin !== survey_url) return;

    const message = event.data.split('=')

    const key = message[0];

    if (key === 'height') {
      if (scenario_button_type == 3) {
        wizLayer.style.visibility = "visible"
        wizModal.style.visibility = "visible"
      } else if (scenario_button_type == 1) {
        pushOverlay.style.visibility = "visible"
      }

      if (window.window.innerWidth < 768){
        iframe.height = "100%";
      } else {
        let value = parseInt(message[1])
        const padding = 30
        const modalHeader = 30
        const contentHeight = (window.innerHeight - padding - modalHeader)

        if (contentHeight < value) {
          value = contentHeight;
        }

        if (scenario_hide_legal_mentions === true){
          value = value - 35
        }

        iframe.height = `${value + 1}px`;
      }
    } else if (key === 'finished') {
      const wizCloseModal = document.getElementById("wizville_modal_close");
      wizCloseModal.classList.add("finished");
      wizModal.scrollTo(0,0)
    }

  }, false);
}

function formatValueWithUnit(value, unit) {
  return value + (unit === 'pixel' ? 'px' : '%');
}

function verticalCenterStyle(scenario) {
  let styles = [ ];

  if (scenario.button_bottom)
    styles.push('bottom:calc(50% + ' + formatValueWithUnit(scenario.button_bottom, scenario.button_bottom_unit) + ');');
  else if (scenario.button_top)
    styles.push('top:calc(50% + ' + formatValueWithUnit(scenario.button_top, scenario.button_top_unit) + ');');
  else
    styles.push('top:50%;bottom:50%;');

  return styles.join('');
}

function horizontalCenterStyle(scenario) {
  let styles = [ ];

  if (scenario.button_left)
    styles.push('left:calc(50% + ' + formatValueWithUnit(scenario.button_left, scenario.button_left_unit) + ');');
  else if (scenario.button_right)
    styles.push('left:calc(50% - ' + formatValueWithUnit(scenario.button_right, scenario.button_right_unit) + ');');
  else
    styles.push('left:50%;');

  return styles.join('');
}

function getRightButtonStyle(scenario) {
  let styles = [ ];

  if (scenario.button_placement === 'right_top') {
    if (scenario.button_rotation.startsWith("vertical")){
      styles.push("margin-right: -12px; margin-top: 24px;");
    }
    styles.push('right:' + formatValueWithUnit((scenario.button_right || 0), scenario.button_right_unit) + ';');
    styles.push('top:' + formatValueWithUnit((scenario.button_top || 0), scenario.button_top_unit) + ';');
  }  else if (scenario.button_placement === 'right_center') {
    if (scenario.button_rotation == "vertical_reversed"){
      styles.push("margin-right: -12px;");
    }
    styles.push('right:' + formatValueWithUnit((scenario.button_right || 0), scenario.button_right_unit) + ';');
    styles.push(verticalCenterStyle(scenario));
  } else if (scenario.button_placement === 'right_bottom') {
    if (scenario.button_rotation == "vertical_reversed"){
      styles.push("margin-bottom: 47px;");
    }
    styles.push('right:' + formatValueWithUnit((scenario.button_right || 0), scenario.button_right_unit) + ' !important;');
    styles.push('bottom:' + formatValueWithUnit((scenario.button_bottom || 0), scenario.button_bottom_unit) + ' !important;');
  }

  return styles.join('');
}

function getLeftButtonStyle(scenario) {
  let styles = [ ];

  if (scenario.button_placement === 'left_top') {
    if (scenario.button_rotation.startsWith("vertical")){
      styles.push("margin-left: -12px; margin-top: 24px;");
    }
    styles.push('left:' + formatValueWithUnit((scenario.button_left || 0), scenario.button_left_unit) + ';');
    styles.push('top:' + formatValueWithUnit((scenario.button_top || 0), scenario.button_top_unit) + ';');
  }  else if (scenario.button_placement === 'left_center') {
    if (scenario.button_rotation.startsWith("vertical")){
      styles.push("margin-left: -12px;");
    }
    styles.push('left:' + formatValueWithUnit((scenario.button_left || 0), scenario.button_left_unit) + ';');
    styles.push(verticalCenterStyle(scenario));
  } else if (scenario.button_placement === 'left_bottom') {
    if (scenario.button_rotation === "vertical_reversed"){
      styles.push("margin-left: -24px; margin-bottom: 24px;");
    }
    styles.push('left:' + formatValueWithUnit((scenario.button_left || 0), scenario.button_left_unit) + ';');
    styles.push('bottom:' + formatValueWithUnit((scenario.button_bottom || 0), scenario.button_bottom_unit) + ';');
  }

  return styles.join('');
}

function getTopButtonStyle(scenario) {
  let styles = [ ];

  if (scenario.button_placement === 'top_left') {
    if (scenario.button_rotation.startsWith("vertical")){
      styles.push("margin-top: 24px; margin-left: -12px;");
    }
    styles.push('left:' + formatValueWithUnit((scenario.button_left || 0), scenario.button_left_unit) + ';');
    styles.push('top:' + formatValueWithUnit((scenario.button_top || 0), scenario.button_top_unit) + ';');
  }  else if (scenario.button_placement === 'top_center') {
    styles.push('top:' + formatValueWithUnit((scenario.button_top || 0), scenario.button_top_unit) + ';');
    styles.push(horizontalCenterStyle(scenario));
  } else if (scenario.button_placement === 'top_right') {
    if (scenario.button_rotation.startsWith("vertical")){
      styles.push("margin-top: 24px; margin-right: -12px;");
    }
    styles.push('right:' + formatValueWithUnit((scenario.button_right || 0), scenario.button_right_unit) + ';');
    styles.push('top:' + formatValueWithUnit((scenario.button_top || 0), scenario.button_top_unit) + ';');
  }

  return styles.join('');
}

function getBottomButtonStyle(scenario) {
  let styles = [ ];

  if (scenario.button_placement === 'bottom_left') {
    if (scenario.button_rotation.startsWith("vertical")){
      styles.push("margin-bottom: 24px; margin-left: -12px;");
    }
    styles.push('left:' + formatValueWithUnit((scenario.button_left || 0), scenario.button_left_unit) + ';');
    styles.push('bottom:' + formatValueWithUnit((scenario.button_bottom || 0), scenario.button_bottom_unit) + ';');
  }  else if (scenario.button_placement === 'bottom_center') {
    styles.push('bottom:' + formatValueWithUnit((scenario.button_bottom || 0), scenario.button_bottom_unit) + ';');
    styles.push(horizontalCenterStyle(scenario));
  } else if (scenario.button_placement === 'bottom_right') {
    if (scenario.button_rotation.startsWith("vertical")){
      styles.push("margin-bottom: 24px; margin-right: -12px;");
    }
    styles.push('right:' + formatValueWithUnit((scenario.button_right || 0), scenario.button_right_unit) + ';');
    styles.push('bottom:' + formatValueWithUnit((scenario.button_bottom || 0), scenario.button_bottom_unit) + ';');
  }

  return styles.join('');
}

function setStyleForWizvilleButton(scenario) {
  let styles = [ 'background-color: ' + scenario.button_color + ';' ];

  let border_top_left = (scenario.button_radius_top_left ? "3px" : "0");
  let border_top_right = (scenario.button_radius_top_right ? "3px" : "0");
  let border_bottom_left = (scenario.button_radius_bottom_left ? "3px" : "0");
  let border_bottom_right = (scenario.button_radius_bottom_right ? "3px" : "0");

  styles.push('border-radius: ' + border_top_left + ' ' + border_top_right + ' ' + border_bottom_right + ' ' + border_bottom_left + ';')
  if (scenario.button_placement.startsWith('right_')) {
    styles.push(getRightButtonStyle(scenario));
  } else if (scenario.button_placement.startsWith('left_')) {
    styles.push(getLeftButtonStyle(scenario));
  } else if (scenario.button_placement.startsWith('top_')) {
    styles.push(getTopButtonStyle(scenario));
  } else if (scenario.button_placement.startsWith('bottom_')) {
    styles.push(getBottomButtonStyle(scenario));
  }

  return styles.join('');
}

function fadeIn(el, maxOpacity){
  el.style.opacity = 0;
  el.style.visibility = "visible";

  (function fade() {
    let val = parseFloat(el.style.opacity);
    if (!((val += .1) > maxOpacity)) {
      el.style.opacity = val;
      requestAnimationFrame(fade);
    } else {
      el.style.opacity = maxOpacity;
    }
  })();
};

function displayButton(scenario) {
  const style = setStyleForWizvilleButton(scenario)

  const elem = `<div id="wizville_btn" class="wizville_btn__` + scenario.button_placement + `--` + scenario.button_rotation + `" style="` + style + `"><img src='https://storage.googleapis.com/wizville-assets-eu/static/images/wizville/public/scenario_button_icon.png'></img>` + scenario.button_label + `</div><div id="wizville_layer"  style="z-index:` + scenario.zindex + `;"></div><div id="wizville_modal" style="overflow: auto; -webkit-overflow-scrolling:touch; z-index:` + (scenario.zindex + 10) + `;"><div id="wizville_modal_header"><span id="wizville_modal_close"></span></div></div>`;
  document.body.insertAdjacentHTML('beforeend', elem);
}

function loadModal(scenario) {
  const elem = `<div id="wizville_layer" style="z-index:` + scenario.zindex + `;"></div><div id="wizville_modal" style="overflow: auto; -webkit-overflow-scrolling:touch; z-index:` + (scenario.zindex + 10) + `;"><div id="wizville_modal_header"><span id="wizville_modal_close"></span></div></div>`;
  document.body.insertAdjacentHTML('beforeend', elem);
}

function displayModal(surveyParams, scenario) {

  const wizCloseModal = document.getElementById("wizville_modal_close");
  const wizLayer = document.getElementById("wizville_layer");
  const wizModal = document.getElementById("wizville_modal");

  if (scenario.button_type == 0) {
    wizModal.style.zIndex = scenario.zindex;
    fadeIn(wizLayer, 0.8);
    fadeIn(wizModal, 1);
  }

  if (document.getElementById("surveyFrame") === null) {
    handleIframeMessage(scenario.button_type, scenario.hide_legal_mentions)
    const survey_url = 'https://avis.wizville.fr/survey/campaign/3557?force_mobile=1&is_iframe=true&nc=1&page=1' + formatSurveyParams(surveyParams);
    const frame = `<iframe id="surveyFrame" title="WizVille web survey" frameborder="0" width="99.9%" height="90%" src="` + survey_url + `"></iframe>`
    wizModal.insertAdjacentHTML('beforeend', frame);
  }

  wizCloseModal.addEventListener('click', closeModal, false);
}

function displayPushOverlay(scenario, surveyParams, scenario_button_type) {
  let wizClosePushOverlay = document.getElementById("wizville_push_overlay_close");
  const wizPageBody = document.body;

  if (document.getElementById("surveyFrame") === null) {
    const survey_url = 'https://avis.wizville.fr/survey/campaign/3557?force_mobile=1&is_iframe=true&nc=1&page=1' + formatSurveyParams(surveyParams);
    const height = formatValueWithUnit(scenario.push_overlay_height, scenario.push_overlay_height_unit);
    const width = formatValueWithUnit(scenario.push_overlay_width, scenario.push_overlay_width_unit);
    let closePosition = '';

    handleIframeMessage(scenario_button_type, scenario.hide_legal_mentions)

    if (scenario.push_overlay_width_unit === 'percent')
      closePosition = "left: calc(100% - " + formatValueWithUnit((100 - scenario.push_overlay_width) / 2, scenario.push_overlay_width_unit) + " - 44px)";
    else
      closePosition = "left: calc(50% + " + formatValueWithUnit(scenario.push_overlay_width / 2, scenario.push_overlay_width_unit) + " - 44px)";

    const frame = `
      <div id="wizville_push_overlay" style="height: ` + height + `;background-color: ` + scenario.push_overlay_color + `;z-index: ` + (scenario.zindex + 20) + `;">
        <div id="wizville_push_overlay_close" style="` + closePosition + `"></div>
        <iframe id="surveyFrame" title="WizVille web survey" frameborder="0" width="` + width + `" height="100%" src="` + survey_url + `"></iframe>

        </div>

        `
    wizPageBody.insertAdjacentHTML('beforeend', frame);
    wizClosePushOverlay = document.getElementById("wizville_push_overlay_close");
  }

  wizClosePushOverlay.addEventListener('click', closePushOverlay, false);
}

function displayScenario(scenario, surveyParams) {
  switch (scenario.button_type) {
    case 0:
      displayButton(scenario);
      const wizButton = document.getElementById("wizville_btn");
      wizButton.addEventListener('click', function() {
        displayModal(surveyParams, scenario);
      });
      break;
    case 1:
      displayPushOverlay(scenario, surveyParams, scenario.button_type);
      break;
    case 2:
      console.log('Scenario not implemented');
      break;
    case 3:
      loadModal(scenario);
      displayModal(surveyParams, scenario);
      break;
  }
}

function parseScenarios(prospectParams) {
  const scenarios = JSON.parse(`{"227":{"active":true,"button_bottom":"0","button_bottom_unit":"pixel","button_color":"#164294","button_label":"Votre avis","button_left":"","button_left_unit":"pixel","button_placement":"right_center","button_radius_bottom_left":true,"button_radius_bottom_right":true,"button_radius_top_left":true,"button_radius_top_right":true,"button_right":"0","button_right_unit":"pixel","button_rotation":"vertical_reversed","button_top":"","button_top_unit":"pixel","button_type":0,"campaign_id":3557,"hide_legal_mentions":false,"id":227,"name":"Bouton web","place_campaign_id":363872,"push_overlay_color":"transparent","push_overlay_height":175,"push_overlay_height_unit":"pixel","push_overlay_width":100,"push_overlay_width_unit":"percent","zindex":1200,"to_source":"pull_web","trigger_conditions":[{"condition":"desktop","condition_type":"device","created_at":"2026-06-25T11:18:44+02:00","id":2914,"input_value":null,"scenario_id":227,"state":"enabled","trigger_type":1,"updated_at":"2026-06-25T11:18:44+02:00"}]},"230":{"active":true,"button_bottom":"20","button_bottom_unit":"percent","button_color":"#164294","button_label":"Votre avis ","button_left":"","button_left_unit":"pixel","button_placement":"right_bottom","button_radius_bottom_left":true,"button_radius_bottom_right":true,"button_radius_top_left":true,"button_radius_top_right":true,"button_right":"","button_right_unit":"pixel","button_rotation":"vertical_reversed","button_top":"","button_top_unit":"pixel","button_type":0,"campaign_id":3557,"hide_legal_mentions":false,"id":230,"name":"Bouton web mobile ","place_campaign_id":363872,"push_overlay_color":"transparent","push_overlay_height":175,"push_overlay_height_unit":"pixel","push_overlay_width":100,"push_overlay_width_unit":"percent","zindex":1200,"to_source":"pull_web","trigger_conditions":[{"condition":"mobile","condition_type":"device","created_at":"2026-06-25T11:19:04+02:00","id":2915,"input_value":null,"scenario_id":230,"state":"enabled","trigger_type":1,"updated_at":"2026-06-25T11:19:04+02:00"}]}}`);
  const metadatas = JSON.parse('{"227":{"service_type":{"field_name":"browserName","default_value":""},"card_status":{"field_name":"url","default_value":""},"surface":{"field_name":"browserVersion","default_value":""},"sort":{"field_name":"browserVersionFull","default_value":""},"ticket_number":{"field_name":"OSNameFull","default_value":""},"city":{"field_name":"resolution","default_value":""}},"230":{"service_type":{"field_name":"browserName","default_value":""},"card_status":{"field_name":"url","default_value":""},"surface":{"field_name":"browserVersion","default_value":""},"sort":{"field_name":"browserVersionFull","default_value":""},"ticket_number":{"field_name":"OSNameFull","default_value":""},"city":{"field_name":"resolution","default_value":""}}}');

  for (var index in scenarios) {
    let triggeredConditionIds = getTriggeredConditionIds(scenarios[index], prospectParams);

    if (triggeredConditionIds) {
      const params = setSurveyParams(prospectParams, metadatas[index], triggeredConditionIds, index, scenarios[index]["to_source"]);
      displayScenario(scenarios[index], params);
    }
  }
}

function loadScenarios(prospectParams) {
  try {
    wizvilleCookiesManager('set', 'session_start_at', Date.now());
    wizvilleCookiesManager('set', 'page_count', (wizvilleCookiesManager('get', 'page_count') + 1));
    if (wizvilleCookiesManager('get', 'first_visit') === "")
      wizvilleCookiesManager('set', 'first_visit', Date.now());
    wizvilleCookiesManager('set', 'page_load', Date.now());
    parseScenarios(prospectParams);
  } catch(error) {
    console.error(error);
  }
}

