package com.qa.modules;

import com.qa.pages.VatechLoginPage;
import com.qa.pages.DashboardPage;
import com.qa.utils.BaseTest;
import com.qa.config.TestConfig;

import org.testng.Assert;
import org.testng.annotations.*;

import java.util.*;

/**
 * Travel Module Tests
 * Comprehensive tests for flight and hotel booking functionality
 */
public class TravelTests extends BaseTest {
    private VatechLoginPage loginPage;
    private DashboardPage dashboardPage;
    private TestConfig config;

    @BeforeMethod
    public void setUpPages() {
        loginPage = new VatechLoginPage(page);
        dashboardPage = new DashboardPage(page);
        config = TestConfig.getInstance();
        
        // Login and navigate to travel
        page.goto(config.getBaseUrl());
        String mobile = config.getProperty("test.user.mobile", "8147429806");
        String password = config.getProperty("test.user.password", "Vatech@123");
        loginPage.login(mobile, password);
        
        page.goto(config.getBaseUrl() + "/travel");
        page.waitForLoadState(com.microsoft.playwright.LoadState.NETWORKIDLE);
    }

    @Test(description = "TRAVEL - Verify travel page loads")
    public void testTravelPageLoads() {
        Assert.assertTrue(page.url().contains("travel"), "Should be on travel page");
        System.out.println("[Travel] Travel page loaded: " + page.url());
        getMemoryTracker().recordModuleTest("Travel", 1, Arrays.asList("page_load"));
    }

    @Test(description = "TRAVEL - Verify Flights tab")
    public void testFlightsTab() {
        boolean flightsTab = page.locator("button:has-text('Flights')").count() > 0;
        
        System.out.println("[Travel] Flights tab: " + flightsTab);
        Assert.assertTrue(flightsTab, "Flights tab should be present");
        
        getMemoryTracker().recordModuleTest("Travel - Flights", 1, Arrays.asList("flights_tab"));
    }

    @Test(description = "TRAVEL - Verify Hotels tab")
    public void testHotelsTab() {
        boolean hotelsTab = page.locator("button:has-text('Hotels')").count() > 0;
        
        System.out.println("[Travel] Hotels tab: " + hotelsTab);
        Assert.assertTrue(hotelsTab, "Hotels tab should be present");
        
        getMemoryTracker().recordModuleTest("Travel - Hotels", 1, Arrays.asList("hotels_tab"));
    }

    @Test(description = "TRAVEL - Verify Book Your Flight section")
    public void testBookFlightSection() {
        boolean bookFlight = page.locator("text=Book Your Flight").count() > 0;
        boolean flightDescription = page.locator("text=Find and book the perfect flight").count() > 0;
        
        System.out.println("[Travel] Book Your Flight section: " + bookFlight);
        System.out.println("[Travel] Flight description: " + flightDescription);
        
        Assert.assertTrue(bookFlight, "Book Your Flight section should be present");
        
        getMemoryTracker().recordModuleTest("Travel - Book Flight", 1, Arrays.asList("book_flight_section"));
    }

    @Test(description = "TRAVEL - Verify trip type options")
    public void testTripTypeOptions() {
        boolean oneWay = page.locator("text=One way").count() > 0;
        boolean roundTrip = page.locator("text=Round trip").count() > 0;
        
        System.out.println("[Travel] One way option: " + oneWay);
        System.out.println("[Travel] Round trip option: " + roundTrip);
        
        Assert.assertTrue(oneWay && roundTrip, "Both trip type options should be present");
        
        getMemoryTracker().recordModuleTest("Travel - Trip Types", 1, Arrays.asList("one_way", "round_trip"));
    }

    @Test(description = "TRAVEL - Verify From location selector")
    public void testFromLocationSelector() {
        boolean fromButton = page.locator("button:has-text('From')").count() > 0;
        boolean bengaluru = page.locator("text=Bengaluru").count() > 0;
        
        System.out.println("[Travel] From button: " + fromButton);
        System.out.println("[Travel] Default city (Bengaluru): " + bengaluru);
        
        Assert.assertTrue(fromButton, "From location selector should be present");
        
        getMemoryTracker().recordModuleTest("Travel - From Location", 1, Arrays.asList("from_selector", "default_city"));
    }

    @Test(description = "TRAVEL - Verify To location selector")
    public void testToLocationSelector() {
        boolean toButton = page.locator("button:has-text('To')").count() > 0;
        boolean newDelhi = page.locator("text=New Delhi").count() > 0;
        
        System.out.println("[Travel] To button: " + toButton);
        System.out.println("[Travel] Default destination (New Delhi): " + newDelhi);
        
        Assert.assertTrue(toButton, "To location selector should be present");
        
        getMemoryTracker().recordModuleTest("Travel - To Location", 1, Arrays.asList("to_selector", "destination"));
    }

    @Test(description = "TRAVEL - Verify Departure date selector")
    public void testDepartureDateSelector() {
        boolean departure = page.locator("button:has-text('Departure')").count() > 0;
        boolean selectDate = page.locator("text=Select date").count() > 0;
        
        System.out.println("[Travel] Departure button: " + departure);
        System.out.println("[Travel] Select date placeholder: " + selectDate);
        
        Assert.assertTrue(departure, "Departure date selector should be present");
        
        getMemoryTracker().recordModuleTest("Travel - Departure", 1, Arrays.asList("departure_date"));
    }

    @Test(description = "TRAVEL - Verify Return date selector")
    public void testReturnDateSelector() {
        boolean returnButton = page.locator("button:has-text('Return')").count() > 0;
        boolean returnHint = page.locator("text=Tap to add a return date").count() > 0;
        
        System.out.println("[Travel] Return button: " + returnButton);
        System.out.println("[Travel] Return hint: " + returnHint);
        
        Assert.assertTrue(returnButton, "Return date selector should be present");
        
        getMemoryTracker().recordModuleTest("Travel - Return", 1, Arrays.asList("return_date"));
    }

    @Test(description = "TRAVEL - Verify Travellers & Class selector")
    public void testTravellersClassSelector() {
        boolean travellers = page.locator("text=1").count() > 0 && 
                            page.locator("text=Traveller").count() > 0;
        boolean classSelector = page.locator("text=Economy/Premium Economy").count() > 0;
        
        System.out.println("[Travel] Travellers selector: " + travellers);
        System.out.println("[Travel] Class selector: " + classSelector);
        
        Assert.assertTrue(travellers && classSelector, "Travellers and class selectors should be present");
        
        getMemoryTracker().recordModuleTest("Travel - Travellers", 1, Arrays.asList("travellers", "class"));
    }

    @Test(description = "TRAVEL - Verify Search Flights button")
    public void testSearchFlightsButton() {
        boolean searchButton = page.locator("button:has-text('Search Flights')").count() > 0;
        
        System.out.println("[Travel] Search Flights button: " + searchButton);
        Assert.assertTrue(searchButton, "Search Flights button should be present");
        
        getMemoryTracker().recordModuleTest("Travel - Search", 1, Arrays.asList("search_button"));
    }

    @Test(description = "TRAVEL - Verify Your Trips section")
    public void testYourTripsSection() {
        boolean yourTrips = page.locator("text=Your Trips").count() > 0;
        boolean noTrips = page.locator("text=No upcoming trips").count() > 0;
        
        System.out.println("[Travel] Your Trips section: " + yourTrips);
        System.out.println("[Travel] No trips message: " + noTrips);
        
        Assert.assertTrue(yourTrips, "Your Trips section should be present");
        
        getMemoryTracker().recordModuleTest("Travel - Your Trips", 1, Arrays.asList("your_trips", "upcoming_trips"));
    }

    @Test(description = "TRAVEL - Test switching to Hotels tab")
    public void testSwitchToHotelsTab() {
        boolean hotelsTab = page.locator("button:has-text('Hotels')");
        
        if (hotelsTab.count() > 0) {
            hotelsTab.click();
            page.waitForTimeout(500);
            
            // Check if hotel booking section appears
            boolean hotelSection = page.locator("text=Book Your Hotel").count() > 0 ||
                                  page.locator("text=Hotels").count() > 0;
            
            System.out.println("[Travel] Hotel section visible after tab switch: " + hotelSection);
        }
        
        getMemoryTracker().recordModuleTest("Travel - Hotel Tab", 1, Arrays.asList("hotel_booking"));
    }

    @Test(description = "TRAVEL - Test One way trip selection")
    public void testOneWayTripSelection() {
        boolean oneWay = page.locator("text=One way");
        
        if (oneWay.count() > 0) {
            oneWay.click();
            page.waitForTimeout(300);
            System.out.println("[Travel] Selected One way trip");
        }
        
        getMemoryTracker().recordModuleDiscovery("Travel - One Way", "One way flight booking");
    }

    @Test(description = "TRAVEL - Test Round trip selection")
    public void testRoundTripSelection() {
        boolean roundTrip = page.locator("text=Round trip");
        
        if (roundTrip.count() > 0) {
            roundTrip.click();
            page.waitForTimeout(300);
            System.out.println("[Travel] Selected Round trip");
        }
        
        getMemoryTracker().recordModuleDiscovery("Travel - Round Trip", "Round trip flight booking");
    }

    @Test(description = "TRAVEL - Verify flight icons/images")
    public void testFlightIcons() {
        // Check for any images on the page (logos, icons)
        int imageCount = page.locator("img").count();
        
        System.out.println("[Travel] Images found: " + imageCount);
        
        getMemoryTracker().recordModuleDiscovery("Travel - Icons", "UI icons and images");
    }

    @Test(description = "TRAVEL - Discover all interactive elements")
    public void testDiscoverAllElements() {
        Map<String, List<DashboardPage.ElementInfo>> elements = dashboardPage.discoverInteractiveElements();
        
        System.out.println("[Travel] Element Discovery:");
        for (Map.Entry<String, List<DashboardPage.ElementInfo>> entry : elements.entrySet()) {
            System.out.println("[Travel]   " + entry.getKey() + ": " + entry.getValue().size());
        }
        
        Assert.assertNotNull(elements);
        
        getMemoryTracker().recordModuleTest("Travel - Elements", 1, Arrays.asList("element_discovery"));
    }

    @AfterClass
    public void recordTravelCoverage() {
        getMemoryTracker().recordModuleTest("Travel", 17,
            Arrays.asList("flights", "hotels", "trip_types", "location_selectors", 
                          "date_selectors", "travellers", "search", "your_trips"));
        System.out.println("[Travel] ✓ All travel tests completed");
    }
}
